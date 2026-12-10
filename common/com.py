#!/usr/bin/env python
# -*- coding: utf-8 -*-
from const import cst

import os
import time
import inspect
import datetime
import smtplib
import pyperclip
import pandas as pd
import pyautogui as pgui
from email.mime.text import MIMEText

# スリープ直接呼び出し
from time import sleep  # noqa: F401  com.sleep() として各モジュールから使う

# display
from common import display
dialog = display.dialog
question = display.question
input_box = display.input_box
dialog_cols = display.dialog_cols
progress = display.progress
close = display.close

# matching
from common import matching
move_pos = matching.move_pos
click_pos = matching.click_pos
match = matching.match
shot_grab = matching.shot_grab


# 日時を文字型で取得
def str_time(msec=False):
    stf = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S,%f')
    if msec:
        return stf[:-3]
    else:
        date_parts = stf.split(',')
        return date_parts[0]


# 時間計測開始
def time_start():
    return time.time()


# 時間計測終了
def time_end(start_time):
    return time.time() - start_time


# 時間の文字列変換
def conv_time_str(num):
    dt = datetime.datetime.fromtimestamp(float(num) + (3600 * -9))
    return f'{'' if 1 == dt.day else str(dt.day - 1) + ' '}{dt.strftime('%H:%M:%S')}'


# 実行機能の取得
def get_method(before=0):
    stack = inspect.stack()[before + 2]
    file = stack.filename.replace(os.getcwd(), '')
    return file[1: file.rfind('.')].replace('\\', '/') + '/' + stack.function


# クリップボードコピペ
def clip_copy(string, enter=None):
    pyperclip.copy(string)
    pgui.hotkey('ctrl' if 'Win' == cst.PC else 'command', 'v')
    if enter:
        pgui.hotkey('enter')


# ログをレベルに応じて出力
def log(msg, lv=''):
    txt = str_time(True) + ' [' + ('ERROR' if 'E' == lv else 'WARNING' if 'W' == lv else 'INFO')
    txt += '] ' + get_method() + ' | ' + msg
    with open(cst.TEMP_PATH[cst.PC] + 'Log/' + str_time().split(' ')[0].replace('-', '') + '.log',
              'a', encoding='utf8') as f:
        f.write(txt + '\n')
    print(txt)

    # エラー時は専用メールで送受信(Mac以外)
    if 'E' == lv and 'Mac' != cst.PC:
        send_mail('エラー発生[ ' + cst.IPS[cst.IP] + ' | ' + cst.IP + ' ]', msg,
                  cst.ERROR_MAIL, cst.ERROR_MAIL, cst.ERROR_MAIL_PW)


# ログフォルダ作成
if not os.path.exists(cst.TEMP_PATH[cst.PC]):
    os.mkdir(cst.TEMP_PATH[cst.PC])
if not os.path.exists(cst.TEMP_PATH[cst.PC] + 'Log'):
    os.mkdir(cst.TEMP_PATH[cst.PC] + 'Log')

# ログファイル削除
files = os.listdir(cst.TEMP_PATH[cst.PC] + 'Log')
files.sort()
for i in range(0, len(files) - cst.KEEP_LOG):
    target_file = files[i]
    os.remove(cst.TEMP_PATH[cst.PC] + 'Log/' + target_file)
    log('ログ削除: ' + target_file)


# メール送信(デフォルトアカウントはブログ)
def send_mail(subject, body, to, account=cst.BLOG_MAIL, password=cst.BLOG_MAIL_PW):

    # パスワード未設定(.env/環境変数の読み込み漏れ)は送信前に検知
    if not password:
        log('メール送信失敗: [' + to + '] ' + subject + ' | パスワード未設定(.envまたは環境変数を確認)')
        return

    try:
        # MIMETextを作成
        msg = MIMEText(body, 'html')
        msg['Subject'] = subject
        msg['To'] = to
        msg['From'] = account

        # サーバを指定する
        server = smtplib.SMTP('smtp.gmail.com', 587)
        # server.auth()
        server.starttls()
        server.login(account, password)

        # メールを送信する
        server.send_message(msg)

        # 閉じる
        server.quit()

        log('メール送信: [' + to + '] ' + subject)

    # 失敗理由もログに残す(INFOで出力し、エラーメールの再帰送信を防ぐ)
    except Exception as e:
        log('メール送信失敗: [' + to + '] ' + subject + ' | ' + type(e).__name__ + ': ' + str(e))


# メニュー系CSV読み込み
def get_menu():
    err_msg = ''
    for file in cst.MENU_CSV:
        # パスワード系はローカル、それ以外はGoogleドライブ
        path = (cst.PW_PATH[cst.PC] if file in cst.PW_CSV else cst.GDRIVE_PATH[cst.PC] + 'menu/')
        try:
            cst.MENU_CSV[file] = pd.read_csv(path + file + '.csv', encoding='cp932')

        except Exception as e:
            log('読み込みエラー: ' + path + file + ' |' + str(e))
            err_msg += '\n　' + path + file

    if 0 < len(err_msg):
        dialog('読み込みエラー\n' + err_msg, '読み込みエラー', 'E')
        return False

    return True
