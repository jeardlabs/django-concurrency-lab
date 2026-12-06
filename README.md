# Django Concurrency Lab

A backend engineering project by [JEARD Labs](https://jeardlabs.com).

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Status](https://img.shields.io/badge/Status-In_development-orange)

## About

This project explores how Django and PostgreSQL behave when multiple requests try to read or modify the same data at the same time.

We use a simple healthcare appointment booking system to study race conditions, database transactions, locking, isolation, idempotency and performance. The same problems occur in banking, trading platforms, e-commerce, logistics and other systems that manage shared resources.

The plan is to reproduce these problems, test different solutions and compare the results.

## The problem

Suppose a doctor has one available appointment slot and two patients try to book it at the same time.

```mermaid
sequenceDiagram
    participant A as Patient A
    participant DB as PostgreSQL
    participant B as Patient B
    A->>DB: Check availability
    DB-->>A: Available
    B->>DB: Check availability
    DB-->>B: Available
    A->>DB: Create booking
    B->>DB: Create booking
    Note over A,B: Two bookings for one slot
```

Without concurrency protection, both requests can succeed. Each request sees an available slot before the other booking is saved.

**The rule is simple: a slot cannot have more than one confirmed appointment at a time.**

One possible solution is to lock the slot row before checking availability:

```mermaid
sequenceDiagram
    participant A as Transaction A
    participant DB as PostgreSQL
    participant B as Transaction B
    A->>DB: BEGIN
    A->>DB: Lock slot (SELECT FOR UPDATE)
    DB-->>A: Lock acquired
    B->>DB: BEGIN
    B->>DB: Lock same slot
    Note over B,DB: Waiting for A
    A->>DB: Check availability and create booking
    A->>DB: COMMIT
    DB-->>B: Lock acquired
    B->>DB: Check availability
    DB-->>B: Already booked
    B->>DB: ROLLBACK
    Note over A,B: One confirmed booking
```

This is the expected behaviour under PostgreSQL's Read Committed isolation level when competing operations follow the same locking protocol. The experiments will verify it and compare it with other approaches.

## Beyond healthcare

| Industry | Similar problem |
| --- | --- |
| Banking | Concurrent withdrawals exceeding an account balance |
| Trading | Concurrent orders exceeding a risk limit |
| E-commerce | Selling more items than are in stock |
| Aviation | Booking the same seat twice |
| Logistics | Assigning the same vehicle to multiple jobs |
| Payments | Duplicate charges caused by request retries |

These are related examples, not additional implementations in this repository.

## Experiments

| # | Experiment | Status |
| --- | --- | --- |
| 01 | Reproducing a race condition | Planned |
| 02 | Testing `transaction.atomic()` | Planned |
| 03 | Row-level locking with `select_for_update()` | Planned |
| 04 | Database constraints | Planned |
| 05 | Conditional updates and optimistic concurrency | Planned |
| 06 | Concurrent booking and cancellation | Planned |
| 07 | Idempotency and request retries | Planned |
| 08 | Rollback and external side effects | Planned |
| 09 | Transaction isolation and MVCC | Planned |
| 10 | Deadlocks and recovery | Planned |
| 11 | Performance and lock contention | Planned |

Both the failing and corrected implementations will be kept reproducible. Unsafe implementations will run only in isolated experiments, not through the normal API.

## Application design

The application is deliberately small. It only needs consultants, availability slots, patients and appointments.

```mermaid
erDiagram
    CONSULTANT ||--o{ AVAILABILITY_SLOT : offers
    AVAILABILITY_SLOT ||--o{ APPOINTMENT : contains
    PATIENT ||--o{ APPOINTMENT : books
```

Cancelled appointments are retained as history. Slots are predefined and assumed not to overlap. All patient data is synthetic.

### Planned API

| Method | Endpoint |
| --- | --- |
| GET | `/api/consultants/` |
| GET | `/api/consultants/{id}/slots/` |
| POST | `/api/appointments/book/` |
| POST | `/api/appointments/{id}/cancel/` |

## Stack

- **Backend:** Python, Django, Django REST Framework
- **Database:** PostgreSQL, Psycopg
- **Testing:** TransactionTestCase, ThreadPoolExecutor, threading.Barrier
- **Tooling:** Docker Compose, Ruff, GitHub Actions, Matplotlib

PostgreSQL is used instead of SQLite because the experiments depend on PostgreSQL's locking and transaction behaviour.

## Testing and benchmarks

Tests will use separate database connections and controlled thread synchronization to reproduce concurrent operations.

We will compare clients competing for the same slot with clients booking different slots, and test cancellation and retry scenarios.

Measurements will include successful and rejected bookings, duplicate operations, transaction failures, throughput, latency (including p50, p95 and p99) and lock waiting time where measurable.

Raw results and test environment details will be published alongside the experiments.

## Getting started

Currently under development. Setup instructions and experiment commands will be added as the implementation progresses.

## Technical paper

**Beyond CRUD: Database Concurrency and Transactional Integrity in Django**

The paper will cover the experiments, implementation decisions, benchmark results and limitations.

**Reference:** JL-ENG-2026-001  
<!-- Add once published: [Read the paper (PDF)](research/JL-ENG-2026-001.pdf) -->

## Limitations

The experiments focus on a Django application backed by PostgreSQL. Distributed transactions and overlapping slot definitions are outside the initial scope. Results should not be treated as proof of correctness in other systems without further testing.

## Author

**Amin Hydar Ali** — Founder & CTO, JEARD Labs

[GitHub](https://github.com/alaminhydar) · [JEARD Labs](https://jeardlabs.com)
