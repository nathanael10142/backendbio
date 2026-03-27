with open('app/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('logger.info(f"✅ {len(tasks)} services de fond démarrés")', 'logger.info(f"✅ {len(tasks)} services de fond démarrés")')

with open('app/main.py', 'w', encoding='utf-8') as f:
    f.write(content)
