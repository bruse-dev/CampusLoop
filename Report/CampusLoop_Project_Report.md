# CampusLoop — Mini Project Report

## 1. Cover Page

- **Institute Name & Logo:** Pune Vidhyarthi Griha's College of Engineering & Technology, 44 Vidyanagari, Parvati, Pune  
  ![Institute Logo](institute_logo.png)
- **Title of the Project:** CampusLoop
- **Student Details:**

| Name | Branch | Div | Roll No. |
|---|---|---:|---|
| Aryan Kale | IT | I | I53 |
| Shreyan Chavan | IT | I | I67 |
| Rudra Sapkar | IT | I | I55 |

- **Guide / Faculty In-charge Name:** Prof. S. R. Suryawanshi
- **Academic Year & Semester:** 2026–27, Semester 1
- **Subject / Course:** Engineering Physics

---

## 2. Acknowledgement

We would like to express our sincere gratitude to our project guide, **Prof. S. R. Suryawanshi**, for her valuable guidance, constant encouragement, and helpful suggestions throughout the course of this mini project. Her support helped us understand the problem clearly and complete the project in a systematic manner.

We are also thankful to our Head of Department, **Prof. Mrs. A. S. Waghmare**, for providing the necessary support and a positive learning environment. We extend our heartfelt thanks to our respected Principal, **Dr. Sandip R. Patil**, and the management of **Pune Vidhyarthi Griha's College of Engineering & Technology, 44 Vidyanagari, Parvati, Pune** for providing the facilities and opportunity to carry out this project work.

Finally, we thank our parents and friends for their continuous encouragement, patience, and support during the development of this project.

---

## 3. Certificate

Certified that Mr./Ms. **Aryan Kale (I53)**, **Shreyan Chavan (I67)**, and **Rudra Sapkar (I55)** of First Year B. Tech. **IT** (Branch), Sem. **1** has completed his/her mini project satisfactorily for the subject of **Engineering Physics** of the department of **First Year Engineering** of **Pune Vidhyarthi Griha's College of Engineering & Technology, 44 Vidyanagari, Parvati, Pune** during the academic year **2026–27**.

**Project Guide:** Prof. S. R. Suryawanshi

**H.O.D.:** Prof. Mrs. A. S. Waghmare

---

## 4. Abstract

CampusLoop is a web-based campus marketplace application developed to help students within the same college buy, sell, or rent useful items in an organized way. The idea came from a common student problem: sometimes items such as stationery or small hostel essentials are needed urgently but only for a short period. Instead of buying everything new or depending on scattered messages, students can use CampusLoop to list items, find available items from their own college, and coordinate an exchange.

The application is built using Python 3 and Flask, with SQLite for data storage and plain HTML with hand-written CSS for the user interface. It provides a profile-picker based demo sign-in, college-scoped listing discovery, listing creation for sell or rent items, an interest form for buyers or renters, and transaction records that track handover and completion. The system records agreements only and does not handle real payments. The project helped us understand practical concepts such as web routing, form handling, database design, validation, session-based access, and modular programming.

---

## 5. Table of Contents

| Section | Contents | Page No. |
|---:|---|---:|
| 1 | Introduction | 5 |
| 2 | Literature Review / Theoretical Background | 6 |
| 3 | Methodology | 7 |
| 4 | Implementation / Experimental Work | 9 |
| 5 | Results & Discussion | 12 |
| 6 | Conclusion | 13 |
| 7 | Appendix | 14 |

---

## 6. Main Report

### 1. Introduction

#### Background

College students often need items like stationery, calculators, drawing tools, books, or hostel-related essentials. In many cases, these items are needed only for a few days. Buying a new item for short-term use is not always practical, and borrowing through informal chats can be confusing because there is no proper record of who owns the item, who is interested, and whether the exchange is completed.

#### Problem Statement

To develop a simple campus marketplace web application that allows students of the same college to list items for sale or rent, discover available items, express interest, and keep a record of the handover and completion of the exchange.

#### Motivation

We faced this problem when we were suddenly asked to buy some stationery which we realized we would need only for a few days. Hostel students face a similar problem as well, because many useful items are needed temporarily. This made us think of creating a platform where such exchanges can be facilitated easily within the campus.

#### Objectives

- To provide a simple platform for students to list items for selling or renting.
- To show available listings from the same college.
- To allow users to express interest in a listing with the required details.
- To maintain transaction records for handover and confirmation.
- To build the project using basic and understandable web development concepts.

#### Scope

CampusLoop is a beginner-level demo project. It uses a profile picker for sign-in instead of a full password-based login system. The application records exchange agreements but does not handle online payments.

---

### 2. Literature Review / Theoretical Background

#### Web Application Basics

A web application works through a browser and a server. The browser sends a request, the server processes it, and a response is sent back as a web page. In this project, Flask is used to handle routes and requests. Each route performs a specific task such as showing the home page, displaying listings, creating a listing, or updating a transaction record.

#### Flask Framework

Flask is a lightweight Python web framework. It is suitable for small projects because it keeps the structure simple and gives control over routing, request handling, and sessions. In CampusLoop, Flask routes connect user actions on the website to Python functions.

#### SQLite Database

SQLite is a simple file-based database. It stores data in tables and supports SQL commands for inserting, reading, and updating records. CampusLoop uses SQLite to store colleges, users, listings, and transaction records.

#### HTML and CSS

HTML is used to structure the pages of the application, while CSS is used for styling. The project uses plain HTML pages with placeholders and hand-written CSS so that the interface remains simple and easy to understand.

#### Sessions, Validation, and Safe Handling

The project uses session-based sign-in to identify the current user. Form inputs are checked before saving data. User-entered values are shown safely on pages, and important actions such as creating listings or updating transaction status are handled through POST requests.

---

### 3. Methodology

#### Tools and Technologies Used

| Category | Tool / Technology |
|---|---|
| Programming language | Python 3 |
| Web framework | Flask |
| Database | SQLite |
| Frontend | Plain HTML, hand-written CSS |
| Development environment | Visual Studio Code, Windows |
| Version control | Git |

#### Team Contributions

| Team Member | Role | Work Done |
|---|---|---|
| Aryan Kale (Person A) | Backend / Data | Worked on application setup, database setup, user data handling, and listing-related modules. |
| Shreyan Chavan (Person B) | Frontend / UI | Worked on web pages, page rendering, styling, and the overall user interface layout. |
| Rudra Sapkar (Person C) | Auth / Transactions | Worked on profile sign-in/sign-out, transaction flow, record handling, and seed data. |

#### Procedure

1. Discussed the common problem faced by students regarding short-term need for stationery and hostel items.
2. Decided the scope of a simple campus marketplace with sell and rent options.
3. Planned the main modules: authentication, listings, transactions, web pages, and database.
4. Designed the database tables for colleges, users, listings, and transaction records.
5. Created the Flask application structure and connected routes.
6. Implemented profile selection, listing creation, listing display, and interest recording.
7. Added transaction status updates for handover and confirmation.
8. Tested the main user flow and corrected issues found during testing.

#### System Block Diagram

```text
+-------------------+        +-----------------------------+        +------------------+
|   User (Browser)  | <----> |      Flask Application      | <----> |  SQLite Database |
|  HTML/CSS Pages   |        |  Routes -> Services -> Repo |        | campusloop.db    |
+-------------------+        +-----------------------------+        +------------------+
                                         |
                                         v
                         +-------------------------------+
                         |   Modules: Auth, Users,       |
                         |   Listings, Transactions, Web |
                         +-------------------------------+
```

#### User Flow Diagram

```text
Start
  |
  v
Open Home Page
  |
  v
Choose Profile
  |
  v
Discover Listings -----------------------> Create New Listing
  |                                              |
  v                                              v
Open Listing Detail                        Save Listing
  |
  v
Express Interest (Buy/Rent)
  |
  v
Owner Marks Handed Over
  |
  v
Recipient Confirms Completion
  |
  v
End
```

---

### 4. Implementation / Experimental Work

#### Database Design

The project uses four main tables:

- **colleges**: stores college details.
- **users**: stores demo user profiles.
- **listings**: stores item details posted by users.
- **transaction_records**: stores interest, handover, and completion details.

#### ER Diagram

```text
+-----------+            +-----------+            +---------------------+
| colleges  | 1        * |   users   | 1        * |      listings       |
|-----------|------------|-----------|------------|---------------------|
| id (PK)   |            | id (PK)   |            | id (PK)             |
| name      |            | name      |            | owner_id (FK)       |
| area      |            | email     |            | title               |
| city      |            | college_id|            | description         |
+-----------+            | created_at|            | category            |
                         +-----------+            | mode                |
                              | 1                | price / rent        |
                              |                  | deposit             |
                              |                  | condition           |
                              |                  | pickup_area         |
                              |                  | status              |
                              |                  +---------------------+
                              |                            | 1
                              |                            |
                              |                            | *
                              |                  +---------------------+
                              +----------------> | transaction_records |
                                         *       |---------------------|
                                                 | id (PK)             |
                                                 | listing_id (FK)     |
                                                 | owner_id (FK)       |
                                                 | recipient_id (FK)   |
                                                 | type                |
                                                 | quantity            |
                                                 | rent_start/end      |
                                                 | status              |
                                                 | confirmed timestamps|
                                                 +---------------------+
```

#### Main Modules Implemented

- **Authentication module:** Allows a user to choose a demo profile, sign in, and sign out.
- **Listing module:** Allows users to add listings, view listing details, search listings, and see their own listings.
- **Transaction module:** Allows a user to express interest in a listing, lets the owner mark the item as handed over, and lets the recipient confirm completion.
- **Web module:** Renders pages using plain HTML files and common layout elements.
- **Database and seed module:** Creates tables and adds sample data for testing and demonstration.

#### Main Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Home page |
| GET | `/profiles` | Profile picker |
| POST | `/profiles/choose` | Sign in selected profile |
| POST | `/profiles/logout` | Sign out |
| GET | `/discover` | View and search listings |
| GET | `/listings/<id>` | View listing details |
| GET | `/listings/new` | Show create listing form |
| POST | `/listings/create` | Save a new listing |
| GET | `/my-listings` | View listings created by the user |
| POST | `/listings/<id>/interested` | Express interest |
| GET | `/my-records` | View transaction records |
| POST | `/records/<id>/handed-over` | Mark item as handed over |
| POST | `/records/<id>/confirm` | Confirm completion |

#### Implementation Notes

- The listing form supports both sell and rent modes.
- Rent listings store rent per hour and availability details.
- Interested users can enter quantity, and for rent items they can enter rent start and end time.
- Transaction records move through stages such as interested, handed over, and completed.
- The application shows only listings relevant to the signed-in user's college.

#### User Interface Description

- **Home page:** Shows the CampusLoop title, a short description, and navigation to profiles and discover.
- **Profile picker page:** Displays demo profiles so a user can sign in as a selected student.
- **Discover listings page:** Shows available listings from the signed-in user's college with search and listing cards.
- **Listing detail page:** Shows full item details and the interest form.
- **Create listing form:** Allows the owner to enter item details for sell or rent mode.
- **My listings page:** Shows listings created by the signed-in user.
- **My records page:** Shows owner and recipient transaction records with action buttons.

---

### 5. Results & Discussion

#### Results

The CampusLoop application was successfully developed and tested locally. The main results observed are:

- Users can select a demo profile and sign in.
- Users can browse available listings from the same college.
- Users can create a listing for selling or renting an item.
- Interested users can submit an interest request for a listing.
- Owners and recipients can view transaction records.
- The owner can mark an item as handed over and the recipient can confirm completion.

#### Discussion

The project solved the basic problem it was designed for: giving students a simple way to list and exchange items that may be needed only for a short time. The sell and rent options make the platform useful for both permanent and temporary needs. The transaction record flow also gives clarity about the status of an exchange.

Since this is a beginner-level project, the focus was kept on core functionality and clear working rather than advanced features. The modular structure made it easier to divide work among team members and understand the project as a whole.

#### Sample Test Cases

| Test Case | Input / Action | Expected Result | Actual Result |
|---|---|---|---|
| Profile sign-in | Select a profile and submit | User is signed in and redirected | Pass |
| View listings | Open Discover page | Available college listings are shown | Pass |
| Create sell listing | Fill valid sell listing form | Listing is created and visible | Pass |
| Create rent listing | Fill valid rent listing form | Rent listing is created and visible | Pass |
| Express interest | Submit interest on available listing | Transaction record is created | Pass |
| Handover and confirm | Owner marks handed over, recipient confirms | Record status becomes completed | Pass |


---

### 6. Conclusion

#### Summary

CampusLoop is a simple campus marketplace web application created to make sharing, selling, and renting of student items easier. The project provides a working flow from sign-in to listing creation, discovery, interest, handover, and completion. It uses Flask, SQLite, HTML, and CSS to implement the main features in a clear and beginner-friendly way.

#### Applications

- Useful for students who need stationery or items for a short period.
- Helpful for hostel students who want to lend or rent common-use items.
- Can be used as a base for a larger campus resource-sharing platform.

#### Future Scope

- Adding proper user registration and login.
- Adding images for listings.
- Adding filters for category, price, and rent/sell mode.
- Adding notifications for interest and status updates.
- Adding an admin panel for managing users and listings.

---

## 7. Appendix

### A. Database Tables (Summary)

- `colleges(id, name, area, city)`
- `users(id, name, email, college_id, created_at)`
- `listings(id, owner_id, title, description, category, mode, price, rent_per_hour, deposit_amount_recorded, condition, pickup_area, negotiable, available_from, available_to, status, created_at)`
- `transaction_records(id, listing_id, owner_id, recipient_id, type, agreed_price, rent_start, rent_end, deposit_amount_recorded, quantity, status, owner_confirmed_at, recipient_confirmed_at, created_at)`

### B. Steps to Run the Project

```bash
pip install -r requirements.txt
python -m app.seed.run_seed
flask --app app run --debug
```

Then open `http://127.0.0.1:5000` in a browser and select a profile.


