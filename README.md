# Step-Empire 🏰

[![CI](https://github.com/harshith1432/Step-Empire/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/Step-Empire/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

**Step-Empire** is a location-based territory capture game where your real-world movement translates into digital domain in a competitive global arena. Walk, run, or cycle to create loops on the map, claim ownership of those areas, and conquer territories from other players.

---

## 🚀 The Vision
To transform daily physical activity into a strategic game of global conquest. Imagine "Fog of World" meets "Civilization" – every step you take in the real world expands your empire's borders.

---

## 🛠️ Technical Architecture

Step-Empire is built on a modern, scalable stack designed for high-performance spatial tracking:

### **Backend (The Core Engine)**
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.13+)
- **Database**: [PostgreSQL](https://www.postgresql.org/) with [PostGIS](https://postgis.net/) for industrial-grade spatial operations.
- **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/) with [GeoAlchemy2](https://geoalchemy2.readthedocs.io/).
- **Auth**: JWT-based Secure Authentication.
- **Key Algorithms**:
  - **Loop Detection**: Real-time analysis of GPS logs using Shapely to identify closed polygons.
  - **Territory Clipping**: Automatic "Capture" mechanic using `ST_Difference` to subtract overlapping areas from rival empires when you conquer new land.

### **Mobile App (The Interface)**
- **Framework**: [React Native](https://reactnative.dev/) with [TypeScript](https://www.typescriptlang.org/).
- **Navigation**: React Navigation (Fluid Stack + Glassmorphic Bottom Tabs).
- **Map Engine**: `react-native-maps` with Google Maps/Apple Maps provider.
- **Styling**: Premium "Glassmorphism" theme for a futuristic, state-of-the-art UI/UX.

### **Admin Dashboard**
- **Tech**: Vanilla HTML5/JS.
- **Stats**: Real-time counters for Userbase, Territory Density, and Total Area Captured.

---

## ✅ What's Implemented (Phase 1)

### **Backend**
- [x] **Secure User Auth**: Signup, Login, and Profile Management.
- [x] **GPS Logging Engine**: Efficiently stores and processes precise spatial data.
- [x] **Territory Logic**: Automated loop detection and area calculation (sqm).
- [x] **Global/City Leaderboards**: Competitive rankings based on total area owned.
- [x] **Achievement System**: Tiered rewards for exploration and expansion.

### **Mobile Frontend**
- [x] **Auth Flow**: High-fidelity Signup/Login screens with validation.
- [x] **Main Navigation**: Sleek, glass-themed bottom tabs.
- [x] **Profile Screen**: Detailed player stats, total area, and achievement showcase.
- [x] **Leaderboard Visualization**: Dynamic ranking lists for Global and City levels.
- [x] **Tracking HUD**: Real-time display of Distance (km) and estimated Area (sqm) during movement.

---

## 🚧 What's Next (Roadmap)

To complete Step-Empire, the following major components are scheduled for implementation:

### **Phase 2: Core Map Polish**
- **Live Sync**: Finalize real-time synchronization of GPS paths to the `/location/update` endpoint.
- **Territory Rendering**: Fetch and render nearby `/territories/nearby` as colored polygons on the mobile map.
- **Dynamic Fog of War**: Visualize explored vs. unexplored areas clearly.

### **Phase 3: Social & Interaction**
- **Empire Wars**: Implement simple interaction mechanics when users' territories overlap.
- **Friends System**: Follow other explorers and see their activity feeds.
- **Social Feed**: A "Chronicle" of major conquests and record-breaking loops.

### **Phase 4: Optimization & Launch**
- **Battery Optimization**: Implement background location tracking with reduced battery drain.
- **Production Deployment**: Dockerize the stack and deploy to AWS/Heroku with SSL.
- **CI/CD**: Set up automated tests for the loop detection algorithm.

---

## ⚙️ Getting Started

### **Backend Setup**
1. Navigate to `backend/`
2. Install dependencies: `pip install -r requirements.txt`
3. Configure PostgreSQL + PostGIS:
   ```bash
   # Ensure your .env has DATABASE_URL
   python init_db.py
   ```
4. Run server: `python main.py`

### **Mobile Setup**
1. Navigate to `mobile/`
2. Install dependencies: `npm install`
3. Link native assets: `npx react-native start` (or use Expo if configured)

---

## 👨‍💻 Contributing
We are in early development. Feel free to open issues or submit PRs focused on the **Phase 2** map features.

**Empire awaits.** 🏰
