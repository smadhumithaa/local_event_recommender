# System Architecture

## Overview
The Local Event Recommender consists of five main modules interacting to provide personalized suggestions.

## Modules
1.  **Event Data Manager**: Responsible for fetching, cleaning, and storing event data from various sources (APIs, Scrapers).
2.  **Location Services**: Handles user geolocation, distance calculations, and radius filtering.
3.  **User Preferences**: Manages user profiles, interest categories, and history.
4.  **Recommendation Engine**: The core logic that matches events to users using content-based and collaborative filtering.
5.  **Notification System**: Sends alerts via Email/SMS/Push based on triggers.

## Architecture Diagram

```mermaid
graph TD
    User[User Interface] <--> Auth[User Auth & Preferences]
    User <--> Loc[Location Services]
    User <--> Rec[Recommendation Engine]
    
    Rec --> Data[Event Data Manager]
    Rec --> Auth
    Rec --> Loc
    
    Data --> DB[(Event Database)]
    Auth --> DB
    
    Notify[Notification System] --> Auth
    Notify --> Data
    Notify --> User
```
