#!/bin/bash
set -e

echo "Installing Ubuntu system dependencies..."
sudo apt-get update
sudo apt-get install -y python3-gi gir1.2-gtk-3.0 python3-gi-cairo gir1.2-notify-0.7 gir1.2-ayatanaappindicator3-0.1

echo "Installing Python dependencies..."
pip3 install -r requirements.txt

echo "Installing Desktop File..."
mkdir -p ~/.local/share/applications/
sed "s|Exec=.*|Exec=python3 $(pwd)/pomodoro/main.py|g" pomodoro-timer.desktop > ~/.local/share/applications/pomodoro-timer.desktop
sed -i "s|Icon=.*|Icon=$(pwd)/assets/work.svg|g" ~/.local/share/applications/pomodoro-timer.desktop

echo "Installation complete! You can now launch 'Pomodoro Timer' from your app menu."
