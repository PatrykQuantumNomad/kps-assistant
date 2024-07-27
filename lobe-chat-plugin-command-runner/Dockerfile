# Dockerfile
#
# This Dockerfile builds and prepares a production-ready image for an Express.js application.
# It uses multi-stage builds to create a minimal final image with only the necessary dependencies.
#
# @version 1.0.0
# @date 2024-06-18
# @copyright 2024 Translucent Computing Inc

# Define the Node version and Linux distro to use
ARG NODE_VERSION=20.14-alpine3.20

# Base image
FROM node:${NODE_VERSION} AS base

# Builder stage
FROM base AS builder

# Enable corepack for package management
RUN corepack enable

# Set the working directory
WORKDIR /app

# Copy package.json and package-lock.json
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the application files
COPY . .

ENV NODE_ENV production

# Build the application
RUN npm run build

# Production image
FROM base AS runner

# Set the working directory
WORKDIR /app

# Set environment variables
ENV NODE_ENV production
ENV HOSTNAME "0.0.0.0"
ENV LOG_LEVEL "info"

ARG PORT=3000
ENV PORT=${PORT}
ARG PROBE_PORT=3200
ENV PROBE_PORT=${PROBE_PORT}
ENV ROARR_LOG=true

ARG SSO_ENABLED=true
ENV SSO_ENABLED=${SSO_ENABLED}

# Create system user and group
RUN addgroup --system --gid 1001 nodejs \
    && adduser --system --uid 1001 expressjs

# Copy necessary files from builder stage and set correct permissions
COPY --from=builder --chown=expressjs:nodejs /app/package*.json ./
COPY --from=builder --chown=expressjs:nodejs /app/public /app/public
COPY --from=builder --chown=expressjs:nodejs /app/dist ./dist

# Install production dependencies only
RUN npm install --only=production \
    && npm cache clean --force \
    && rm -rf /tmp/* /var/cache/apk/* /root/.npm /root/.node-gyp

# Switch to non-root user
USER expressjs

# Expose the application port
EXPOSE ${PORT}

# Add health check to ensure the container is running properly
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s CMD curl -f http://localhost:${PROBE_PORT}/health || exit 1

# Command to run the application
CMD ["node", "dist/server.js"]
