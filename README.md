# 🧊 AI Powered Smart Refrigerator Management System

An intelligent refrigerator inventory management system that uses **YOLOv3, OpenCV, Flask, and SQLite** to detect selected food items through a camera and manage refrigerator inventory automatically.

This project was developed as a **Final Year B.Tech Computer Science Engineering project**.

## 🚀 Project Overview

The system combines computer vision with inventory management to help track food items inside a refrigerator.

The current AI detection module uses the **YOLOv3 COCO pretrained model** and focuses on three food classes:

* 🍎 Apple
* 🍊 Orange
* 🍌 Banana

When an item is detected through the live camera, the system applies tracking logic to prevent repeated counting while the same object remains visible. When the object is removed and detected again later, it can be added as a new inventory event.

## ✨ Features

* AI-based object detection using YOLOv3
* Live camera detection with OpenCV
* Automatic inventory updates from live detections
* Duplicate detection protection for continuously visible objects
* Inventory quantity management
* Add and remove inventory items
* Expiry-date monitoring
* Shopping-list management
* Refrigerator shelf/location management
* Dashboard with inventory statistics
* Flask REST API endpoints
* User authentication and session management
* SQLite database integration
* Raspberry Pi deployment target

## 🧠 AI Detection

The current development/demo version uses the standard **YOLOv3 COCO pretrained model**.

Only the following COCO classes are accepted by the application's inventory detection logic:

| Class  | Inventory Mapping |
| ------ | ----------------- |
| Apple  | Apple             |
| Orange | Orange            |
| Banana | Banana            |

The project is structured so that a custom food-item dataset can be introduced in a future version for additional classes and improved domain-specific detection.

## 📹 Live Camera → Inventory

One of the main features of the project is the connection between computer vision and inventory management.

```text
Camera
   ↓
OpenCV
   ↓
YOLOv3 Detection
   ↓
Object Tracking
   ↓
Stable Detection
   ↓
Inventory Update
   ↓
SQLite Database
   ↓
Dashboard / Inventory
```

The live tracking logic is designed to:

1. Detect an object.
2. Wait for a stable detection.
3. Add the item to inventory once.
4. Prevent repeated additions while the same object remains visible.
5. Detect when the object leaves the camera view.
6. Allow the same item to be counted again when it reappears.

## 🔌 REST API

The Flask backend provides API endpoints used by the application frontend.

Examples include:

```text
/api/dashboard
/api/inventory
/api/live-items
/api/detect
```

These endpoints allow the frontend to retrieve dashboard information, inventory data, live detection information, and detection-related results.

## 🛠️ Tech Stack

### Backend

* Python
* Flask
* Flask-WTF

### Computer Vision / AI

* YOLOv3
* OpenCV
* NumPy
* Pillow
* Imutils

### Database

* SQLite

### Frontend

* HTML
* CSS
* JavaScript

### Deployment Target

* Raspberry Pi
* Camera module
