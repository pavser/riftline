# Линия разлома

MOBA 3 на 3: тринадцать героев, две линии, город, который разваливается по кубикам. Можно играть с ботами, по локальной сети и через Steam. Любительская игра, мы делаем её для себя и друзей.

![Лаунчер](launcher.jpg)

## Скачать

Нужен только лаунчер. Он сам поставит игру и дальше будет обновлять её и себя.

| Система | Файл |
|---|---|
| Windows 10 и 11 | [RiftlineLauncher.exe](https://github.com/pavser/riftline/releases/latest/download/RiftlineLauncher.exe) |
| macOS 14 и новее, процессор Apple (M1 и новее) | [RiftlineLauncher-mac-apple.tar.gz](https://github.com/pavser/riftline/releases/latest/download/RiftlineLauncher-mac-apple.tar.gz) |
| macOS 14 и новее, процессор Intel | [RiftlineLauncher-mac-intel.tar.gz](https://github.com/pavser/riftline/releases/latest/download/RiftlineLauncher-mac-intel.tar.gz) |
| Linux, Ubuntu 22.04 и новее | [RiftlineLauncher-linux.tar.gz](https://github.com/pavser/riftline/releases/latest/download/RiftlineLauncher-linux.tar.gz) |

Игра занимает около 340 МБ. Папку можно выбрать в самом лаунчере.

## Первый запуск

У лаунчера нет платной подписи, поэтому система один раз спросит разрешение.

- **Windows.** В синем окне «Система Windows защитила ваш компьютер» нажмите «Подробнее», потом «Выполнить в любом случае».
- **macOS.** Распакуйте архив двойным щелчком и перенесите программу в «Программы». Откройте её, в предупреждении нажмите «Готово». Затем в «Системных настройках», раздел «Конфиденциальность и безопасность», внизу нажмите «Всё равно открыть».
- **Linux.** Распакуйте архив и запустите `RiftlineLauncher`.

Для игры через Steam откройте Steam и войдите в аккаунт до запуска игры.

## Если что-то не так

Кнопка «Проверить файлы» в лаунчере находит и заменяет испорченные файлы. Журнал лаунчера лежит в файле `log.txt`:

- Windows: `%LOCALAPPDATA%\Riftline Launcher`
- macOS: `~/Library/Application Support/Riftline Launcher`
- Linux: `~/.local/share/Riftline Launcher`
