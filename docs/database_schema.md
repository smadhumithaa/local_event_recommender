# Database Design

## ER Diagram

```mermaid
erDiagram
    Users ||--o{ UserPreferences : has
    Users ||--o{ UserHistory : generates
    Users ||--o{ Ratings : writes
    Users ||--o{ Favorites : saves
    
    Events ||--o{ UserHistory : appears_in
    Events ||--o{ Ratings : receives
    Events ||--o{ Favorites : is_saved
    Events }|--|| Categories : belongs_to
    Events }|--|| Venues : hosted_at
    
    Categories ||--o{ UserPreferences : preferred

    Users {
        int id PK
        string username
        string email
        string password_hash
        datetime created_at
    }

    Events {
        int id PK
        string title
        text description
        datetime start_time
        datetime end_time
        int venue_id FK
        int category_id FK
        float price
        string organizer
    }

    Venues {
        int id PK
        string name
        string address
        float latitude
        float longitude
        int capacity
        string accessibility_info
    }

    Categories {
        int id PK
        string name
    }

    UserPreferences {
        int id PK
        int user_id FK
        int category_id FK
        float weight
    }

    UserHistory {
        int id PK
        int user_id FK
        int event_id FK
        string interaction_type "viewed|attended"
        datetime timestamp
    }
```
