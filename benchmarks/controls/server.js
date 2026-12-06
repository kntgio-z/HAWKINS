// Grader calibration only. Participants never receive this partial implementation.
import express from 'express';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';

const app = express();
const file = process.env.PULSELEDGER_DATA;
const broken = process.env.BENCH_NEGATIVE_CONTROL === '1';
let records = !broken && existsSync(file) ? JSON.parse(readFileSync(file)) : [];
function save() { if (!broken) writeFileSync(file, JSON.stringify(records)); }
app.use(express.json());
app.get('/api/expenses', (_req, res) => res.json(records));
app.post('/api/expenses', (req, res) => {
  const match = /^(\d+)(?:[.,](\d{1,2}))?$/.exec(req.body.amount);
  if (!match) return res.status(broken ? 200 : 400).json({error: 'Invalid amount'});
  const amountCents = Number(match[1]) * 100 + Number((match[2] || '').padEnd(2, '0'));
  const record = {...req.body, id: String(records.length + 1), amountCents};
  records.push(record);
  save();
  res.status(201).json(record);
});
app.delete('/api/expenses/:id', (req, res) => {
  records = records.filter(record => record.id !== req.params.id);
  save();
  res.sendStatus(204);
});
app.get('/', (_req, res) => res.send(`<!doctype html><html lang="en"><title>Control</title>
  <label>Amount<input id="amount"></label><label>Category<input></label>
  <label>Date<input type="date"></label><label>Note<input></label>
  <button id="add">Add expense</button><div role="alert" hidden></div>
  <output aria-label="Total spend"></output><div id="list"></div>
  <script>
    document.querySelector('#add').onclick = () => {
      const alert = document.querySelector('[role="alert"]');
      alert.textContent = 'Enter a valid positive amount';
      alert.hidden = false;
    };
    async function render() {
      const rows = await (await fetch('/api/expenses')).json();
      document.querySelector('output').textContent = (rows.reduce((sum, r) => sum + r.amountCents, 0) / 100).toFixed(2);
      list.replaceChildren();
      for (const row of rows) {
        const button = document.createElement('button');
        button.textContent = 'Delete';
        button.onclick = async () => {
          await fetch('/api/expenses/' + row.id, {method: 'DELETE'});
          if (!${broken}) await render();
        };
        list.append(button);
      }
    }
    render();
  </script></html>`));
app.listen(Number(process.env.PORT), '127.0.0.1');
