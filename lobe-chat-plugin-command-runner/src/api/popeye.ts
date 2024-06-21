/**
 * @file popeye.ts
 * @description Plugin API endpoint for handling popeye commands. Posts the command to a microservice and returns the execution results.
 * @version 1.0.0
 * @date 2024-06-04
 * @copyright 2024 Translucent Computing Inc
 */

import commandHandler from "./commandHandler.js"
import { CommandType } from "./type.js"

export default commandHandler(CommandType.popeye)
