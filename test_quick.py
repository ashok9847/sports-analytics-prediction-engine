#!/usr/bin/env python
"""Quick test to verify code structure"""

import sys
sys.path.insert(0, '.')

try:
    print("Testing imports...")
    from src.data.football import generate_football_data
    print("✓ Football module")
    
    from src.models import ModelTrainer
    print("✓ Models module")
    
    from src.visualization import SportVisualizer
    print("✓ Visualization module")
    
    print("\nTesting data generation...")
    X, y, feats, labels = generate_football_data(N=100)
    print(f"✓ Generated {X.shape[0]} samples with {X.shape[1]} features")
    
    print("\nTesting model training...")
    trainer = ModelTrainer()
    results = trainer.train_models(X, y)
    print(f"✓ Trained {len(results)} models")
    
    for model_name, result in results.items():
        print(f"  - {model_name}: {result['accuracy']*100:.2f}%")
    
    print("\n✓ All tests passed!")
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
