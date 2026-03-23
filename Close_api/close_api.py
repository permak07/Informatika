import requests
import base64
import time

API_KEY = "0e9c1391b800f202b9211045785890645aea15bae394524486b9fafd55645e2f"
HEADERS = {"x-apikey": API_KEY}

url = input("Введите URL: ").strip()
url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")

resp = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=HEADERS)

if resp.status_code == 200:
    stats = resp.json()["data"]["attributes"]["last_analysis_stats"]
    malicious = stats.get("malicious", 0)
    print("\nСтатистика:")
    print(f"  Вредоносных: {malicious}")
    print(f"  Подозрительных: {stats.get('suspicious', 0)}")
    print(f"  Не обнаружено: {stats.get('undetected', 0)}")
    print(f"  Безопасных: {stats.get('harmless', 0)}\n")
    print("Вредоносный!" if malicious > 0 else "✅ Чистый")
else:
    print("Отчёта нет. Запускаем сканирование...")
    scan_resp = requests.post("https://www.virustotal.com/api/v3/urls",
                              headers=HEADERS, data={"url": url})
    if scan_resp.status_code != 200:
        print("Не удалось запустить сканирование.")
        exit()

    analysis_id = scan_resp.json()["data"]["id"]
    print(f"Анализ запущен (ID: {analysis_id}). Ждём...")

    for _ in range(10):
        time.sleep(5)
        result_resp = requests.get(f"https://www.virustotal.com/api/v3/analyses/{analysis_id}",
                                   headers=HEADERS)
        if result_resp.status_code != 200:
            continue
        status = result_resp.json()["data"]["attributes"]["status"]
        if status == "completed":
            stats = result_resp.json()["data"]["attributes"]["stats"]
            malicious = stats.get("malicious", 0)
            print("\n Результаты анализа:")
            print(f"  Вредоносных: {malicious}")
            print(f"  Подозрительных: {stats.get('suspicious', 0)}")
            print(f"  Не обнаружено: {stats.get('undetected', 0)}")
            print(f"  Безопасных: {stats.get('harmless', 0)}\n")
            print("Вредоносный!" if malicious > 0 else "Чистый")
            break
        elif status == "failed":
            print("Анализ завершился ошибкой.")
            break
    else:
        print("Превышено время ожидания.")