import base64
import zlib
import urllib.request

diagram = """
graph TD
    A-->B;
"""

compressed = zlib.compress(diagram.encode('utf-8'), 9)
b64_data = base64.urlsafe_b64encode(compressed).decode('utf-8')

url = f"https://kroki.io/mermaid/png/{b64_data}"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as response, open("test_kroki.png", 'wb') as out_file:
        out_file.write(response.read())
    print("Success")
except Exception as e:
    print("Error:", e)
