run: server bot

server:
	uvicorn server:app --reload --host 0.0.0.0 --port 8080

bot:
	uv run -m bot
