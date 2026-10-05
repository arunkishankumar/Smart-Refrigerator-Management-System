# 🧊 AI Powered Smart Refrigerator Management System

An AI-powered smart refrigerator management system designed to automate food inventory management using **YOLOv3, OpenCV, Flask, SQLite, and Computer Vision**.

The system detects selected food items through a camera, tracks detected objects to prevent duplicate counting, and automatically updates refrigerator inventory.

> **Final-Year B.Tech Computer Science Engineering Project**

---

## 📌 Project Overview

The **Smart Refrigerator Management System** is a computer-vision-based application designed to automate and simplify refrigerator inventory management.

The current implementation uses the **YOLOv3 COCO pretrained model** and supports the following food classes:

- 🍎 Apple
- 🍊 Orange
- 🍌 Banana

The live camera system detects supported objects and uses object-tracking logic to determine when an object is newly detected, remains visible, or has been removed.

When a stable new object is detected, the system can automatically increase its inventory quantity. If the same object remains visible in front of the camera, duplicate inventory updates are prevented. When the object leaves the camera view and later appears again, it can be treated as a new inventory event.

The current version is primarily a **development and demonstration implementation**. A custom dataset and formal AI evaluation are planned as future improvements.

---

## ✨ Features

### 🤖 AI-Based Object Detection

- YOLOv3-based object detection
- OpenCV integration
- COCO pretrained model
- Detection of selected fruit classes
- Confidence score display
- Bounding-box visualization
- Application-level filtering of unsupported COCO classes

### 📷 Live Camera Detection

- Real-time webcam detection
- Live bounding boxes
- Object names and confidence scores
- Continuous camera streaming
- Stable detection before inventory update
- Live object tracking

### 📦 Automatic Inventory Management

- Automatic inventory quantity updates
- Duplicate-count prevention
- Object removal detection
- Re-detection after an object leaves the camera view
- SQLite-based inventory storage
- Shelf and product mapping

### 🛒 Shopping List

- Shopping-list management
- Removed-item tracking
- Inventory-related shopping information

### 🌡️ Refrigerator Management

- Shelf configuration
- Temperature-related shelf settings
- Product expiry information
- Inventory organization by location, category, and expiry

### 🌐 Web Dashboard

- Flask-based web application
- Inventory dashboard
- Live camera page
- Product detection page
- Shopping list
- Refrigerator settings
- REST-style API endpoints

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Application development |
| Flask | Web framework |
| YOLOv3 | Object detection |
| OpenCV | Computer vision and camera processing |
| NumPy | Numerical operations |
| Pillow | Image processing |
| SQLite | Database |
| HTML5 | Frontend structure |
| CSS3 | Frontend styling |
| JavaScript | Client-side interaction |
| Flask-WTF | Forms and validation |
| Git & GitHub | Version control |

---

## 🧠 System Architecture

```text
                 ┌──────────────────────┐
                 │      Web Browser     │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │     Flask Server     │
                 └──────────┬───────────┘
                            │
             ┌──────────────┼──────────────┐
             │              │              │
             ▼              ▼              ▼
      ┌────────────┐ ┌────────────┐ ┌──────────────┐
      │ Live Camera│ │ Inventory  │ │ Shopping List│
      │   Module   │ │   Module   │ │    Module   │
      └─────┬──────┘ └──────┬─────┘ └──────────────┘
            │               │
            ▼               ▼
      ┌────────────┐  ┌──────────────┐
      │  OpenCV    │  │    SQLite    │
      └─────┬──────┘  └──────────────┘
            │
            ▼
      ┌────────────┐
      │   YOLOv3   │
      │  Detection │
      └─────┬──────┘
            │
            ▼
      ┌────────────┐
      │Class Filter│
      │  Tracking  │
      └─────┬──────┘
            │
            ▼
      ┌────────────┐
      │ Stable New │
      │  Object    │
      └─────┬──────┘
            │
            ▼
      ┌────────────┐
      │ Inventory  │
      │   +1       │
      └────────────┘
```

---

## 📁 Project Structure

```text
Smart-Refrigerator-Management-System/
│
├── ai/
│   └── camera.py
│
├── docs/
│   ├── Project Proposal.pdf
│   └── screenshots/
│
├── models/
│   └── detect_v3.py
│
├── routes/
│   ├── api.py
│   ├── auth.py
│   ├── detect.py
│   ├── inventory.py
│   ├── live.py
│   ├── settings.py
│   └── shopping.py
│
├── services/
│   ├── detection_service.py
│   ├── inventory_service.py
│   └── shopping_service.py
│
├── static/
├── templates/
│
├── yolov3/
│   ├── coco.names
│   ├── yolov3.cfg
│   └── yolov3.weights   # Download separately; not included in Git
│
├── .gitattributes
├── .gitignore
├── LICENSE
├── README.md
├── YOLO_MODEL_SETUP.txt
├── app.py
├── backup.py
├── config.py
├── forms.py
├── logger.py
├── requirements.txt
├── test_api.py
├── utils.py
└── vrbs.py

> Local databases, generated files, model weights, and runtime files should be excluded from Git through `.gitignore` where appropriate.

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/arunkishan2205/Smart-Refrigerator-Management-System.git
cd Smart-Refrigerator-Management-System
```

### 2. Create a Virtual Environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Application

Review the project configuration before running the application.

For production usage, sensitive values such as Flask `SECRET_KEY` should be supplied through environment variables rather than committed to source control.

---

## 🧠 YOLO Model Setup

This project currently uses the **YOLOv3 pretrained COCO model**.

Place the required model files inside:

```text
yolov3/
├── coco.names
├── yolov3.cfg
└── yolov3.weights   # Download separately; not included in Git
```

The application currently processes only these supported COCO classes:

```text
apple
orange
banana
```

Application-level filtering prevents unrelated COCO detections from being added to refrigerator inventory.

See `YOLO_MODEL_SETUP.txt` for additional setup information.

---

## ▶️ Running the Application

Start the Flask application:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

The application may also be accessible through the computer's LAN IP address when configured for network access.

---

## 🔗 Main Application Routes

| Route | Purpose |
|---|---|
| `/` | Login entry point |
| `/login` | User login |
| `/home` | Main dashboard |
| `/detect` | Image/object detection |
| `/live_detect` | Live camera detection |
| `/video_feed` | Live camera stream |
| `/api/live-items` | Current live detection data |
| `/api/dashboard` | Dashboard data |
| `/api/detect` | Detection API |
| `/api/inventory` | Inventory API |
| `/view-content` | Refrigerator inventory |
| `/shopping-list` | Shopping list |
| `/refrigerator-settings` | Refrigerator settings |

---

## 📡 API Overview

### Dashboard

```text
GET /api/dashboard
```

Returns dashboard-related information.

### Live Items

```text
GET /api/live-items
```

Provides current live detection/inventory information.

### Inventory

```text
GET /api/inventory
```

Provides inventory-related information.

### Detection

```text
GET/POST /api/detect
```

Handles detection requests according to the configured application flow.

---

## 📷 Live Camera → Inventory Workflow

The live inventory workflow follows these stages:

```text
Camera
   ↓
OpenCV Frame Capture
   ↓
YOLOv3 Detection
   ↓
Supported-Class Filtering
   ↓
Object Tracking
   ↓
Stable Detection Check
   ↓
New Object Confirmation
   ↓
Inventory +1
   ↓
SQLite Database
   ↓
Dashboard / Inventory UI
```

### Duplicate Prevention

The tracking logic is designed to prevent the same visible object from continuously increasing inventory quantity.

```text
Object detected
      ↓
Track created
      ↓
Object remains stable
      ↓
Inventory +1
      ↓
Object remains visible
      ↓
No additional inventory update
      ↓
Object disappears
      ↓
Track reset
      ↓
Object appears again
      ↓
New detection event
```

---

## 🗄️ Inventory Management

The application uses SQLite for refrigerator-related data.

The inventory system supports:

- Product identification
- Shelf assignment
- Quantity tracking
- Expiry dates
- Inventory display
- Adding detected products
- Removing products
- Shopping-list integration

---

## 🧪 Testing & Evaluation

### Functional Testing

The current live camera implementation has been functionally tested for:

- Apple detection
- Orange detection
- Banana detection
- Stable detection
- Inventory `+1` update
- Duplicate-count prevention
- Object removal/reset
- Re-detection after removal
- Live API responses
- Camera streaming

The live workflow successfully demonstrated the intended detection → tracking → inventory update behavior for the supported fruit classes.

### AI Accuracy Evaluation

Functional testing should **not** be interpreted as object-detection accuracy.

Formal AI evaluation is planned using a project-specific test dataset with ground-truth annotations.

Planned metrics:

- Precision
- Recall
- F1-score
- mAP@0.5
- mAP@0.5:0.95

---

## 📊 Current Evaluation Status

| Evaluation Area | Status |
|---|---|
| Flask application | ✅ Working |
| SQLite integration | ✅ Working |
| YOLOv3 loading | ✅ Working |
| Camera streaming | ✅ Working |
| Apple live detection | ✅ Functionally tested |
| Orange live detection | ✅ Functionally tested |
| Banana live detection | ✅ Functionally tested |
| Duplicate prevention | ✅ Functionally tested |
| Object removal/reset | ✅ Functionally tested |
| Re-detection | ✅ Functionally tested |
| Precision/Recall evaluation | ⏳ Planned |
| F1-score evaluation | ⏳ Planned |
| mAP evaluation | ⏳ Planned |
| Final project-wide testing | ⏳ Planned |

---

## ⚠️ Limitations

1. The current detection model is based on the pretrained COCO dataset rather than a refrigerator-specific custom dataset.
2. Only selected COCO classes are processed by the application.
3. Detection performance can vary with lighting, camera angle, object size, occlusion, and background conditions.
4. The current tracking approach is application-level tracking rather than a dedicated multi-object tracking framework.
5. Formal AI performance metrics have not yet been finalized.
6. The current version is primarily intended for development and demonstration.

---

## 🚀 Future Improvements

- Custom refrigerator-specific dataset
- More food/product classes
- Improved object tracking
- Dedicated multi-object tracking
- Improved duplicate-count handling
- Expiry-date notifications
- Low-stock alerts
- Food freshness estimation
- Mobile application
- Raspberry Pi deployment
- Cloud synchronization
- User notifications
- Improved dashboard analytics
- Formal benchmark evaluation

---

## 🖼️ Screenshots / Demo

The following screenshots demonstrate the major features of the Smart Refrigerator Management System.

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### AI Detection

![AI Detection](docs/screenshots/ai-detection.png)

### Inventory Management

![Inventory](docs/screenshots/inventory.png)

### Live Camera Detection

The live camera module detects the currently supported fruit classes using YOLOv3 COCO.

#### Apple Detection

![Live Camera - Apple](docs/screenshots/live-camera-apple.png)

#### Orange Detection

![Live Camera - Orange](docs/screenshots/live-camera-orange.png)

#### Banana Detection

![Live Camera - Banana](docs/screenshots/live-camera-banana.png)

### Shopping List

![Shopping List](docs/screenshots/shopping-list.png)

### Quick Actions

![Quick Actions](docs/screenshots/quick-action.png)

### Refrigerator Temperature

![Temperature](docs/screenshots/temperature.png)


## 🔐 Security & Repository Hygiene

The repository should not contain:

- Database files containing private/local data
- Secret keys
- Passwords
- Environment secrets
- Unnecessary runtime files
- Large generated files

Use `.gitignore` to exclude local and sensitive files.

For production-style deployment, use environment variables for secrets and configuration values.

---

## 📌 Project Status

The repository has completed its security and public-release audit. The project is ready for public GitHub release, while formal AI evaluation and final project-wide testing remain planned future work.

The current implementation has been functionally tested for Live Camera → Inventory workflows using YOLOv3 COCO with supported classes including apple, orange, and banana.

---

## 👨‍💻 Author

**Arun Kumar**

B.Tech Computer Science Engineering

ABES Engineering College, Ghaziabad

- GitHub: https://github.com/arunkishan2205
- LinkedIn: https://www.linkedin.com/in/arun-kishan-527a56263

---

## 📄 License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for the full license text.

## ⭐ Acknowledgements

This project uses open-source technologies and pretrained computer-vision resources including:

- Flask
- OpenCV
- YOLOv3
- COCO dataset/model
- SQLite
- Python
