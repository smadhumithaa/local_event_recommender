def verify_ui_imports():
    try:
        import streamlit
        import streamlit_folium
        from src.ui import app
        from src.ui import auth_view
        from src.ui import home_view
        from src.ui import explore_view
        from src.ui import details_view
        from src.ui import user_view
        print("UI Imports Successful")
    except ImportError as e:
        print(f"Import Error: {e}")
    except Exception as e:
        # App execution might fail without streamlit context, but imports should work
        print(f"Execution Error (Expected if not running in Streamlit): {e}")

if __name__ == "__main__":
    verify_ui_imports()
