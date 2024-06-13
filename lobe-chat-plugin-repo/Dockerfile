FROM nginx:1.27.0-alpine3.19-slim

# Copy nginx configuration file
COPY helm/nginx.conf /etc/nginx/nginx.conf

# Copy the public folder
COPY public /usr/share/nginx/html/public
