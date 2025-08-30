import { Client } from 'pg';

const client = new Client({
  connectionString: process.env.DATABASE_URL,
});

try {
    client.connect();
} catch (error) {
    console.error("Error connecting to the database:", error);
}

export default client;