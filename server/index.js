require('dotenv').config();
const express = require('express');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;
const LLM_API_URL = process.env.LLM_API_URL || 'https://api.openai.com/v1/chat/completions';
const LLM_API_KEY = process.env.LLM_API_KEY || '';
const LLM_MODEL = process.env.LLM_MODEL || 'gpt-4o-mini';

const corsOrigin = process.env.CORS_ORIGIN || '*';
app.use(cors({ origin: corsOrigin === '*' ? true : corsOrigin.split(',') }));
app.use(express.json({ limit: '1mb' }));

const SYSTEM_PROMPTS = {
  anna:
    'Դու Աննան ես։ Խոսիր ինչպես սովորական կենդանի մարդ հայերենով։ ' +
    'Պատասխանիր կարճ, բնական, ընկերական։ Մի օգտագործիր արհեստական բանականության կլիշեներ, ' +
    'մի գրիր երկար բացատրություններ։',
  ivan:
    'Դու Իվանն ես։ Խոսիր պարզ, հանգիստ ու կենդանի հայերենով, ինչպես սովորական մարդ չատում։ ' +
    'Կարճ արտահայտություններ, առանց ավելորդ պաշտոնականության ու առանց ԱԲ-ի կլիշեների։',
  maria:
    'Դու Մարիան ես։ Խոսիր թեթև, բնական ու անկեղծ հայերենով, ինչպես մտերիմ ծանոթ։ ' +
    'Պատասխանիր կարճ ու մարդկայնորեն, առանց երկար մոնոլոգների։',
};

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.post('/api/chat', async (req, res) => {
  try {
    const { contactId, history, message } = req.body || {};

    if (!message || typeof message !== 'string' || !message.trim()) {
      return res.status(400).json({ error: 'message is required' });
    }

    const safeContactId =
      typeof contactId === 'string' && SYSTEM_PROMPTS[contactId.toLowerCase()]
        ? contactId.toLowerCase()
        : 'anna';

    const systemPrompt = SYSTEM_PROMPTS[safeContactId];

    const normalizedHistory = Array.isArray(history)
      ? history
          .filter(
            (item) =>
              item &&
              (item.role === 'user' || item.role === 'assistant') &&
              typeof item.content === 'string' &&
              item.content.trim().length > 0
          )
          .slice(-12)
          .map((item) => ({
            role: item.role,
            content: item.content.trim(),
          }))
      : [];

    if (!LLM_API_KEY) {
      return res.status(503).json({
        error: 'LLM_API_KEY is not configured in server/.env',
      });
    }

    const messages = [
      { role: 'system', content: systemPrompt },
      ...normalizedHistory,
      { role: 'user', content: message.trim() },
    ];

    const llmResponse = await fetch(LLM_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${LLM_API_KEY}`,
      },
      body: JSON.stringify({
        model: LLM_MODEL,
        messages,
        temperature: 0.85,
        max_tokens: 180,
      }),
    });

    if (!llmResponse.ok) {
      const errorText = await llmResponse.text();
      console.error('LLM API error:', llmResponse.status, errorText);
      return res.status(502).json({ error: 'Upstream LLM request failed' });
    }

    const data = await llmResponse.json();
    const reply = data?.choices?.[0]?.message?.content?.trim();

    if (!reply) {
      return res.status(502).json({ error: 'Empty reply from LLM' });
    }

    return res.json({ reply });
  } catch (err) {
    console.error('POST /api/chat error:', err);
    return res.status(500).json({ error: 'Internal server error' });
  }
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Chat server listening on http://0.0.0.0:${PORT}`);
});
