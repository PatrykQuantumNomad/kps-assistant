import pino, { Logger } from "pino";

const isDevelopment = process.env.NODE_ENV !== 'production';

export const logger: Logger = pino(
  isDevelopment? {
    transport: {
      target: 'pino-pretty',
      options: {
        colorize: process.env.NODE_ENV!== 'production',
      },
    },
  } : {
    // Fallback options when not in development mode
    level: process.env.LOG_LEVEL
  }
);

export default logger;
