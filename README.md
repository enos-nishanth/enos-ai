# ENOS.AI — Personal AI Assistant

> Building a personal AI assistant while learning AI Engineering through practical implementation.

**Project:** ENOS.AI  
**Vision:** Digital Enos  
**Last Updated:** 29 December 2026  
**Status:** Under Development

---

## 1. Project Overview

ENOS.AI is a personal AI assistant designed to evolve into a personalized digital assistant.

The primary objective is to build a working AI application while learning AI Engineering concepts through practical implementation.

The application will initially support basic AI conversations and gradually evolve with authentication, persistent chat history, personalized AI memory, and additional intelligent capabilities.

### Project Goals

- Build a functional personal AI assistant.
- Integrate Large Language Models (LLMs).
- Implement secure user authentication.
- Store conversations and messages in a database.
- Develop personalized AI memory.
- Understand and implement AI Engineering concepts practically.

---

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | Backend API framework |
| Groq | LLM provider |
| Mock Provider | Testing without an external LLM |
| SQLAlchemy | ORM |
| MariaDB / MySQL | Database |
| XAMPP | Local database environment |
| HTML | Frontend structure |
| CSS | Frontend styling |
| JavaScript | Frontend interactions |
| pwdlib | Password hashing |
| Argon2 | Password hashing algorithm |

**Planned technology:**
- JWT authentication
- User-specific AI memory
- Persistent conversation management

---

## 3. Development Environment

**Project location:**

`D:\Python projects\enos-ai`

**Environment:**
- Python virtual environment: `.venv`
- Backend: FastAPI
- Database: MariaDB/MySQL through XAMPP
- Database name: `enos_ai`
- Database management: phpMyAdmin

Database credentials are currently configured for local development. They will be secured before production deployment.

---

## 4. Project Architecture

Current target architecture:

```text
enos-ai/
│
├── app/
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── conversation.py
│   │   └── message.py
│   │
│   ├── schemas/
│   │   ├── chat.py
│   │   ├── auth.py
│   │   └── user.py
│   │
│   ├── services/
│   │   ├── provider.py
│   │   ├── token_budget.py
│   │   └── auth_service.py
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   └── chat.py
│   │
│   ├── static/
│   │   └── index.html
│   │
│   ├── config.py
│   ├── database.py
│   └── main.py
│
├── create_tables.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

This is the planned structure. Files will be introduced as development progresses.

---

## 5. Implemented Features

The following components have been completed:

### Backend
- FastAPI application setup
- Health endpoint
- Basic chat endpoint
- Groq provider integration
- Mock LLM provider
- Provider abstraction

### AI Engineering
- LLM fundamentals
- Context window understanding
- Token management
- Token budgeting
- Temperature, Top-K and Top-P

### Database
- SQLAlchemy integration
- MariaDB/MySQL connection
- Database configuration
- User model
- Users table creation

### Frontend
- Basic HTML chat interface
- CSS styling
- JavaScript chat interactions

### Security — In Progress
- Installed `pwdlib`
- Selected Argon2 for password hashing
- Password hashing service is the next implementation task

---

## 6. Database Design

### Current Table: users

| Column | Data Type | Description |
|---|---|---|
| id | Integer | Primary key |
| name | String(100) | User name |
| email | String(255) | Unique email |
| password_hash | String(255) | Hashed password |
| created_at | DateTime | Account creation time |

### Planned Tables

**conversations**
- id
- user_id
- title
- created_at
- updated_at

**messages**
- id
- conversation_id
- role
- content
- created_at

Additional fields may be introduced as requirements evolve.

---

## 7. Authentication & Security Roadmap

Authentication will be implemented in the following order:

1. Password hashing using Argon2.
2. Password verification.
3. User registration.
4. User login.
5. JWT authentication.
6. Protected API endpoints.

Passwords will never be stored as plain text.

---

## 8. AI Conversation & Memory Architecture

ENOS.AI will maintain two distinct types of information.

### Chat History

Stores the actual conversation between the user and the AI.

Examples:
- User messages
- Assistant responses
- Conversation timestamps
- Conversation ownership

### AI Memory

Stores selected, useful information about the user that can improve future responses.

Examples:
- User preferences
- Learning progress
- Important decisions
- Long-term project context

**Important architectural decision:**

Chat history and AI memory are separate concepts.

The database will be the source of truth for users and conversations.

The backend will retrieve conversation history using the authenticated user's identity and ownership. Client-submitted history will not be trusted as the source of authenticated conversation data.

---

## 9. Development Roadmap

| Phase | Task | Status |
|---|---|---|
| 1 | LLM Fundamentals | Completed |
| 2 | FastAPI Setup | Completed |
| 3 | LLM Integration | Completed |
| 4 | Token Budgeting | Completed |
| 5 | Database Connection | Completed |
| 6 | User Model & Table | Completed |
| 7 | Password Hashing | In Progress |
| 8 | User Registration | Pending |
| 9 | User Login | Pending |
| 10 | JWT Authentication | Pending |
| 11 | Conversation Model | Pending |
| 12 | Message Model | Pending |
| 13 | Conversation Persistence | Pending |
| 14 | Chat History Retrieval | Pending |
| 15 | AI Memory | Pending |
| 16 | Frontend Authentication | Pending |
| 17 | Complete Chat Integration | Pending |

---

## 10. Learning Approach

ENOS.AI is also a practical AI Engineering learning project.

Each new concept will follow this learning sequence:

1. Concept
2. Why it is needed
3. General syntax
4. Important properties and parameters
5. Simple example
6. Practical implementation
7. Practice exercise
8. Review and assessment

The focus is on understanding concepts through building real features rather than studying excessive theory.

---

## 11. Current Development Task

**Topic: Password Hashing**

Library installation:

```bash
pip install "pwdlib[argon2]"
```

Next steps:

1. Verify `pwdlib` installation.
2. Understand password hashing.
3. Understand Argon2 and salt.
4. Create password hashing service.
5. Test password hashing.
6. Test correct password verification.
7. Test incorrect password rejection.
8. Integrate hashing into user registration.

---

## 12. Future Vision

ENOS.AI will gradually evolve beyond a basic chatbot.

Potential future capabilities:

- Personalized AI assistant
- Persistent chat history
- Long-term AI memory
- User-specific context retrieval
- Multiple LLM providers
- Intelligent task assistance
- Personalized learning assistance
- Digital Enos

These are future goals, not currently implemented features.

---

## 13. Development Principles

- Build incrementally.
- Preserve working features.
- Keep the architecture understandable.
- Learn fundamentals before advanced concepts.
- Maintain secure authentication.
- Keep database ownership checks on the backend.
- Avoid unnecessary complexity.
- Test every important implementation.

---

**ENOS.AI — Building an AI assistant, one practical step at a time.**