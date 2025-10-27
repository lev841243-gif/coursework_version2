import requests
import json
import os
from datetime import datetime


class CatBackup:
    def __init__(self, token):
        self.token = token
        self.yd_headers = {'Authorization': f'OAuth {token}'}
        self.yd_base = 'https://cloud-api.yandex.net/v1/disk/resources'

    def get_cat_image(self, text):
        """Получает картинку котика с текстом"""
        apis = [
            lambda: self._fetch_image(f"https://cataas.com/cat/says/{text}"),
            lambda: self._fetch_image("https://api.thecatapi.com/v1/images/search", True),
            lambda: self._fetch_image("https://placekitten.com/400/300")
        ]

        for api in apis:
            try:
                result = api()
                if result:
                    print(f"✅ Получено: {len(result)} байт")
                    return result
            except Exception as e:
                continue
        raise Exception("Все API недоступны")

    def _fetch_image(self, url, is_json=False):
        """Вспомогательный метод для загрузки изображения"""
        if is_json:
            data = requests.get(url, timeout=10).json()
            url = data[0]['url']
        return requests.get(url, timeout=10).content

    def upload_to_yadisk(self, folder, filename, file_data):
        """Загружает файл на Яндекс.Диск"""
        # Создаем папку
        requests.put(f"{self.yd_base}?path={folder}", headers=self.yd_headers)

        # Получаем ссылку для загрузки
        upload_url = requests.get(
            f"{self.yd_base}/upload?path={folder}/{filename}&overwrite=true",
            headers=self.yd_headers
        ).json()['href']

        # Загружаем файл
        requests.put(upload_url, data=file_data)
        return len(file_data)

    def save_info(self, data, filename="backup_info.json"):
        """Сохраняет информацию в JSON"""
        try:
            with open(filename, 'r') as f:
                existing = json.load(f)
        except FileNotFoundError:
            existing = []

        existing.append(data)
        with open(filename, 'w') as f:
            json.dump(existing, f, indent=2)


def main():
    # Получаем данные
    text = input("Текст для картинки: ").strip()
    token = input("Токен Яндекс.Диска: ").strip()
    group = input("Название группы: ").strip()

    if not all([text, token, group]):
        print("❌ Все поля обязательны!")
        return

    # Очищаем имя файла
    filename = f"{''.join(c for c in text if c.isalnum() or c in (' ', '-', '_'))}.jpg"

    try:
        # Создаем экземпляр и выполняем backup
        backup = CatBackup(token)

        print("🔄 Получаем картинку...")
        image_data = backup.get_cat_image(text)

        print("📤 Загружаем на Яндекс.Диск...")
        file_size = backup.upload_to_yadisk(group, filename, image_data)

        # Сохраняем информацию
        backup.save_info({
            "file_name": filename,
            "size_bytes": file_size,
            "upload_date": datetime.now().isoformat(),
            "text": text,
            "group": group
        })

        # Сохраняем локально
        with open(f"local_{filename}", 'wb') as f:
            f.write(image_data)

        print(f"✅ Готово! Файл: {group}/{filename} ({file_size} байт)")

    except Exception as e:
        print(f"❌ Ошибка: {e}")


if __name__ == "__main__":
    main()
    input("\nНажмите Enter для выхода...")