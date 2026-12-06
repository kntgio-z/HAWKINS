import express from 'express';
import { createServer } from 'vite';

const app = express();
app.use(express.json());
// Replace the empty collection with persistent CRUD before Vite's fallback.
app.get('/api/expenses', (_request, response) => response.json([]));
const vite = await createServer({ server: { middlewareMode: true } });
app.use(vite.middlewares);
app.listen(Number(process.env.PORT || 4173), '127.0.0.1');
