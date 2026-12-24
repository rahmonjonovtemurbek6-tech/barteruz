# BarterUz — Splash, phone registration and Telegram helper

## 1. Backend
Open terminal in `backend`:
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## 2. Frontend
Open another terminal in `frontend`:
```bash
npm install
npm run dev
```
Open the Vite address shown in terminal.

## 3. Test phone registration
If `SMS_GATEWAY_URL` is not configured and backend `DEBUG=1`, the API returns a **development test code** on screen. This is only for local testing. It does not send a real SMS.

For real verification, connect an SMS provider and configure `SMS_GATEWAY_URL` and `SMS_GATEWAY_TOKEN`. The configured endpoint must accept JSON:
`{"phone":"+998901234567","message":"BarterUz tasdiqlash kodi: 123456"}`.
Set `DEBUG=0` in production. Never expose development codes in a public deployment.

## 4. Telegram bot
1. In Telegram, open `@BotFather`, create a bot with `/newbot`, and copy its token.
2. Set `BOT_TOKEN` to that token and `BOT_WEB_URL` to your deployed website URL.
3. In `telegram_bot` folder run `python bot.py`.

The bot provides the BarterUz link and help. Telegram bots cannot send SMS to an arbitrary phone number. The six-digit registration code is delivered through an SMS provider; the Telegram bot is a separate helper channel.

## 5. Important
- Do not publish `.env` files or bot tokens.
- Use HTTPS, set a strong `SECRET_KEY`, `DEBUG=0`, and configure `ALLOWED_HOSTS` before deployment.
- Add rate limiting and provider-specific SMS credentials before public launch.
