import asyncio
import streamlit as st
from dataclasses import dataclass
from typing import Optional, List, Dict
from openai import AsyncOpenAI
import pandas as pd
from datetime import datetime

# Configure Streamlit page
st.set_page_config(
    page_title="Inventory Management Agent",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-message {
        padding: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.25rem;
        color: #155724;
    }
    .error-message {
        padding: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.25rem;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

@dataclass
class InventoryItem:
    id: int
    name: str
    quantity: int
    last_updated: str = None

class InventoryManager:
    def __init__(self):
        if 'inventory' not in st.session_state:
            st.session_state.inventory = [
                InventoryItem(1, "Laptop", 10, datetime.now().strftime("%Y-%m-%d %H:%M")),
                InventoryItem(2, "Mouse", 50, datetime.now().strftime("%Y-%m-%d %H:%M")),
                InventoryItem(3, "Keyboard", 30, datetime.now().strftime("%Y-%m-%d %H:%M"))
            ]
    
    def get_inventory(self) -> List[InventoryItem]:
        return st.session_state.inventory
    
    def add_item(self, name: str, quantity: int) -> str:
        if not name or quantity < 0:
            return "Error: Invalid name or quantity"
        
        new_id = max([item.id for item in st.session_state.inventory], default=0) + 1
        new_item = InventoryItem(
            id=new_id,
            name=name,
            quantity=quantity,
            last_updated=datetime.now().strftime("%Y-%m-%d %H:%M")
        )
        st.session_state.inventory.append(new_item)
        return f"✅ Successfully added {name} with quantity {quantity}"
    
    def update_item(self, item_id: int, name: str, quantity: int) -> str:
        if not name or quantity < 0:
            return "Error: Invalid name or quantity"
        
        for item in st.session_state.inventory:
            if item.id == item_id:
                item.name = name
                item.quantity = quantity
                item.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
                return f"✅ Successfully updated item ID {item_id}"
        return f"❌ Error: Item with ID {item_id} not found"
    
    def delete_item(self, item_id: int) -> str:
        for i, item in enumerate(st.session_state.inventory):
            if item.id == item_id:
                deleted_item = st.session_state.inventory.pop(i)
                return f"✅ Successfully deleted {deleted_item.name}"
        return f"❌ Error: Item with ID {item_id} not found"
    
    def search_items(self, query: str) -> List[InventoryItem]:
        if not query:
            return st.session_state.inventory
        return [item for item in st.session_state.inventory 
                if query.lower() in item.name.lower()]

def main():
    # Header
    st.markdown('<h1 class="main-header">📦 Inventory Management Agent</h1>', unsafe_allow_html=True)
    
    # Initialize inventory manager
    inventory_manager = InventoryManager()
    
    # Sidebar for operations
    with st.sidebar:
        st.header("🛠️ Operations")
        operation = st.selectbox(
            "Choose Operation",
            ["View Inventory", "Add Item", "Update Item", "Delete Item", "Search Items"]
        )
        
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")
        total_items = len(inventory_manager.get_inventory())
        total_quantity = sum(item.quantity for item in inventory_manager.get_inventory())
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Items", total_items)
        with col2:
            st.metric("Total Quantity", total_quantity)
    
    # Main content area
    if operation == "View Inventory":
        st.header("📋 Current Inventory")
        
        inventory = inventory_manager.get_inventory()
        if inventory:
            # Convert to DataFrame for better display
            df_data = []
            for item in inventory:
                df_data.append({
                    "ID": item.id,
                    "Name": item.name,
                    "Quantity": item.quantity,
                    "Last Updated": item.last_updated or "N/A"
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Download option
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv,
                file_name=f"inventory_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No items in inventory")
    
    elif operation == "Add Item":
        st.header("➕ Add New Item")
        
        with st.form("add_item_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Item Name", placeholder="Enter item name")
            with col2:
                quantity = st.number_input("Quantity", min_value=0, value=1)
            
            submitted = st.form_submit_button("Add Item", type="primary")
            
            if submitted:
                if name:
                    result = inventory_manager.add_item(name, quantity)
                    if result.startswith("✅"):
                        st.success(result)
                        st.rerun()
                    else:
                        st.error(result)
                else:
                    st.error("Please enter an item name")
    
    elif operation == "Update Item":
        st.header("✏️ Update Item")
        
        inventory = inventory_manager.get_inventory()
        if inventory:
            # Select item to update
            item_options = {f"{item.name} (ID: {item.id})": item.id for item in inventory}
            selected_item = st.selectbox("Select Item to Update", list(item_options.keys()))
            
            if selected_item:
                item_id = item_options[selected_item]
                current_item = next(item for item in inventory if item.id == item_id)
                
                with st.form("update_item_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        name = st.text_input("Item Name", value=current_item.name)
                    with col2:
                        quantity = st.number_input("Quantity", min_value=0, value=current_item.quantity)
                    
                    submitted = st.form_submit_button("Update Item", type="primary")
                    
                    if submitted:
                        result = inventory_manager.update_item(item_id, name, quantity)
                        if result.startswith("✅"):
                            st.success(result)
                            st.rerun()
                        else:
                            st.error(result)
        else:
            st.info("No items available to update")
    
    elif operation == "Delete Item":
        st.header("🗑️ Delete Item")
        
        inventory = inventory_manager.get_inventory()
        if inventory:
            # Select item to delete
            item_options = {f"{item.name} (ID: {item.id}, Qty: {item.quantity})": item.id for item in inventory}
            selected_item = st.selectbox("Select Item to Delete", list(item_options.keys()))
            
            if selected_item:
                item_id = item_options[selected_item]
                
                st.warning("⚠️ This action cannot be undone!")
                
                col1, col2, col3 = st.columns([1, 1, 2])
                with col1:
                    if st.button("🗑️ Delete", type="primary"):
                        result = inventory_manager.delete_item(item_id)
                        if result.startswith("✅"):
                            st.success(result)
                            st.rerun()
                        else:
                            st.error(result)
                with col2:
                    if st.button("❌ Cancel"):
                        st.rerun()
        else:
            st.info("No items available to delete")
    
    elif operation == "Search Items":
        st.header("🔍 Search Items")
        
        search_query = st.text_input("Search by name", placeholder="Enter search term")
        
        if search_query:
            results = inventory_manager.search_items(search_query)
            
            if results:
                st.success(f"Found {len(results)} item(s)")
                
                df_data = []
                for item in results:
                    df_data.append({
                        "ID": item.id,
                        "Name": item.name,
                        "Quantity": item.quantity,
                        "Last Updated": item.last_updated or "N/A"
                    })
                
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No items found matching your search")
        else:
            st.info("Enter a search term to find items")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; padding: 1rem;'>"
        "Built with ❤️ using Streamlit | Inventory Management Agent"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
