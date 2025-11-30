# Workout Log App

FastAPI を用いて作成した筋トレ記録アプリです。  
日々のトレーニング内容（種目・重量・回数・日付）を記録し、一覧で振り返ることができます。

## Overview

本アプリは FastAPI の学習と、個人のトレーニング管理の効率化を目的に制作しています。  
データベースへの記録、バリデーション、UI との連携など、Webアプリの基本的な構成を一通り実装しています。

## Features

- **記録の追加**（種目・重量・回数・日付）
- **一覧表示（/list）**
- **編集（/edit/{id}）**
- **削除（/delete/{id}）**
- 入力値の **バリデーション**
- SQLite を利用したデータ永続化
- Jinja2 テンプレートによる HTML 描画

## Tech Stack

- Python
- FastAPI
- SQLite
- Jinja2
- Uvicorn

## Directory Structure

