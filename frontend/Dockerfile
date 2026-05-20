FROM node:20-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy the rest of the React code
COPY . .

EXPOSE 5173

# Start Vite, exposed to the network
CMD ["npm", "run", "dev", "--", "--host"]