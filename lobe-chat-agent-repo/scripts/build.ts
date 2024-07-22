import { consola } from 'consola';
import { readJSONSync, writeJSONSync } from 'fs-extra';
import { merge } from 'lodash-es';
import { Dirent, existsSync, promises as fs  } from 'node:fs';
import { resolve } from 'node:path';
import { zodToJsonSchema } from 'zod-to-json-schema';

import { Parser } from './Parser';
import { agents, config, localesDir, meta, publicDir, schemasDir, imageDir, indexImagesPath, publicAgentList } from './const';
import { LobeAgent, lobeAgentSchema } from './schema/agentMeta';
import { checkDir, checkJSON, findDuplicates, getLocaleAgentFileName } from './utils';

class Builder {
  private agents: Dirent[];
  private isPublicBuild: boolean;
  private publicFilesList: string[];

  constructor(agents: Dirent[]) {
    checkDir(publicDir);
    this.agents = agents;
    this.isPublicBuild = this.getBuildType();
    this.publicFilesList = publicAgentList;
  }

  /**
   * Determines if a file is part of the public subset.
   * @param file The file to check.
   * @returns True if the file is public, false otherwise.
   */
  private isPublicFile = (file: Dirent): boolean => {
    // Assuming publicFilesList contains the list of public file names
    return this.publicFilesList.includes(file.name);
  };

  /**
   * Reads the environment variable to determine the build type.
   * @returns True if the build is public, false if private.
   */
  private getBuildType = (): boolean => {
    const buildType = process.env.BUILD_TYPE || 'private';
    return buildType.toLowerCase() === 'public';
  };

  /**
   * build single locale agents
   * @param locale
   */
  private buildSingleLocaleAgents = (locale: string, isPublic: boolean) => {
    const agentIndex: LobeAgent[] = [];
    for (const file of this.agents) {
      // if file is not JSON or does not match the privacy type, skip it
      if (!checkJSON(file) || (isPublic && !this.isPublicFile(file))) continue;

      const { content, locale: defaultLocale, id } = Parser.parseFile(file.name);

      const localeFileName = getLocaleAgentFileName(id, locale);

      // find correct agent content
      let agent: LobeAgent;
      if (defaultLocale === locale) {
        agent = content;
      } else {
        // if locale agent is not exist, skip it
        const filePath = resolve(localesDir, localeFileName);
        if (!existsSync(filePath)) continue;

        // merge default agent with data
        const data = readJSONSync(filePath);
        agent = merge({}, content, data);
      }

      // write agent to public dir      
      writeJSONSync(resolve(publicDir, localeFileName), agent);


      // add agent meta to index
      agentIndex.push({
        author: agent.author,
        createAt: agent.createAt,
        homepage: agent.homepage,
        identifier: agent.identifier,
        meta: agent.meta,
        schemaVersion: agent.schemaVersion,
      });
    }

    return agentIndex.sort(
      // @ts-ignore
      (a, b) => new Date(b.createAt) - new Date(a.createAt),
    );
  };

  run = async () => {
    this.buildSchema();
    await this.buildFullLocaleAgents(this.isPublicBuild);
    await this.copyImages();
  };

  buildSchema = () => {
    consola.start(`build agent schema`);
    checkDir(schemasDir);
    checkDir(resolve(publicDir, 'schema'));

    const schema = zodToJsonSchema(lobeAgentSchema);
    const fileName = `lobeAgentSchema_v${meta.schemaVersion}.json`;
    writeJSONSync(resolve(schemasDir, fileName), schema);
    writeJSONSync(resolve(publicDir, 'schema', fileName), schema);
    consola.success(`build success`);
  };

  buildFullLocaleAgents = async (isPublic: boolean) => {
    for (const locale of config.outputLocales) {
      consola.start(`build ${locale}`);

      const agents = this.buildSingleLocaleAgents(locale,isPublic);
      consola.info(`collected ${agents.length} agents`);

      let tags = [];

      agents.forEach((agent) => {
        tags = [...tags, ...agent.meta.tags];
      });

      tags = findDuplicates(tags);

      const agentsIndex = { ...meta, tags, agents };

      const indexFileName = getLocaleAgentFileName('index', locale);
      writeJSONSync(resolve(publicDir, indexFileName), agentsIndex);
      consola.success(`build ${locale}`);
    }
  };

  copyImages = async () => {
    consola.start('copy images');
    await this.copyDirectory(imageDir, indexImagesPath);
    consola.success('images copied');
  };

  copyDirectory = async (src: string, dest: string) => {
    await fs.mkdir(dest, { recursive: true });
    const entries = await fs.readdir(src, { withFileTypes: true });
    for (const entry of entries) {
      const srcPath = resolve(src, entry.name);
      const destPath = resolve(dest, entry.name);
      if (entry.isDirectory()) {
        await this.copyDirectory(srcPath, destPath);
      } else {
        await fs.copyFile(srcPath, destPath);
      }
    }
  };
}

await new Builder(agents).run();
