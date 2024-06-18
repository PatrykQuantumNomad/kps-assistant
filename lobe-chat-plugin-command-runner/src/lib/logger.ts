import pino, { Logger } from "pino";

const isDevelopment = process.env.NODE_ENV !== 'production';

export const logger: Logger = pino(
  isDevelopment? {
    transport: {
      target: 'pino-pretty',
      options: {
        colorize: true
      },
    },
    level: 'debug'
  } : {
    level: 'debug',
  }
);

export default logger;
