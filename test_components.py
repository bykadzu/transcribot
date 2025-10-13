"""
Test script for modern UI components

Tests the glassmorphic components including GlassFrame, ModernButton,
ModernCard, ModernInput, and ModernSwitch.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import customtkinter as ctk
from design_system.components import (
    GlassFrame, ModernButton, ModernCard, ModernInput, ModernSwitch
)
from design_system.colors import ColorPalette


def test_components():
    """Test all modern components"""
    
    # Create main window
    app = ctk.CTk()
    app.title("Modern Components Test")
    app.geometry("800x600")
    
    # Set dark mode
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # Configure background
    app.configure(fg_color=ColorPalette.get_theme_color('background', 'dark'))
    
    # Create main container
    main_frame = ctk.CTkFrame(app, fg_color="transparent")
    main_frame.pack(fill="both", expand=True, padx=20, pady=20)
    
    # Test GlassFrame
    print("Testing GlassFrame...")
    glass_frame = GlassFrame(
        main_frame,
        elevation='medium',
        width=700,
        height=100
    )
    glass_frame.pack(pady=10, padx=10, fill="x")
    
    label = ctk.CTkLabel(
        glass_frame,
        text="GlassFrame with Medium Elevation",
        font=("Segoe UI", 16, "bold")
    )
    label.pack(pady=20)
    
    # Test ModernButton variants
    print("Testing ModernButton...")
    button_frame = GlassFrame(main_frame, elevation='low', height=100)
    button_frame.pack(pady=10, padx=10, fill="x")
    
    button_container = ctk.CTkFrame(button_frame, fg_color="transparent")
    button_container.pack(pady=20)
    
    primary_btn = ModernButton(
        button_container,
        text="Primary",
        variant='primary',
        command=lambda: print("Primary clicked")
    )
    primary_btn.pack(side="left", padx=5)
    
    secondary_btn = ModernButton(
        button_container,
        text="Secondary",
        variant='secondary',
        command=lambda: print("Secondary clicked")
    )
    secondary_btn.pack(side="left", padx=5)
    
    ghost_btn = ModernButton(
        button_container,
        text="Ghost",
        variant='ghost',
        command=lambda: print("Ghost clicked")
    )
    ghost_btn.pack(side="left", padx=5)
    
    danger_btn = ModernButton(
        button_container,
        text="Danger",
        variant='danger',
        command=lambda: print("Danger clicked")
    )
    danger_btn.pack(side="left", padx=5)
    
    # Test ModernCard
    print("Testing ModernCard...")
    card = ModernCard(
        main_frame,
        elevation='medium',
        hover_effect=True,
        width=700,
        height=120
    )
    card.pack(pady=10, padx=10, fill="x")
    
    card_label = ctk.CTkLabel(
        card,
        text="ModernCard with Hover Effect",
        font=("Segoe UI", 14, "bold")
    )
    card_label.pack(pady=10)
    
    card_desc = ctk.CTkLabel(
        card,
        text="Hover over this card to see the elevation change",
        font=("Segoe UI", 12)
    )
    card_desc.pack(pady=5)
    
    # Test ModernInput
    print("Testing ModernInput...")
    input_frame = GlassFrame(main_frame, elevation='low', height=100)
    input_frame.pack(pady=10, padx=10, fill="x")
    
    input_label = ctk.CTkLabel(
        input_frame,
        text="ModernInput with Focus Animation:",
        font=("Segoe UI", 12)
    )
    input_label.pack(pady=(10, 5))
    
    modern_input = ModernInput(
        input_frame,
        placeholder_text="Type something...",
        width=400
    )
    modern_input.pack(pady=5)
    
    # Test ModernSwitch
    print("Testing ModernSwitch...")
    switch_frame = GlassFrame(main_frame, elevation='low', height=80)
    switch_frame.pack(pady=10, padx=10, fill="x")
    
    switch_container = ctk.CTkFrame(switch_frame, fg_color="transparent")
    switch_container.pack(pady=20)
    
    switch_label = ctk.CTkLabel(
        switch_container,
        text="ModernSwitch:",
        font=("Segoe UI", 12)
    )
    switch_label.pack(side="left", padx=(0, 10))
    
    modern_switch = ModernSwitch(
        switch_container,
        text="Toggle Me",
        command=lambda: print(f"Switch toggled: {modern_switch.get()}")
    )
    modern_switch.pack(side="left")
    
    print("\nAll components created successfully!")
    print("Close the window to end the test.")
    
    # Run the app
    app.mainloop()


if __name__ == "__main__":
    test_components()
