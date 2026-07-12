# Use Node base image
FROM node:20-alpine

WORKDIR /workspace

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source code
COPY . .

# Build production bundle
RUN npm run build

# Expose Next.js default port
EXPOSE 3000

# Start app
CMD ["npm", "run", "start"]
