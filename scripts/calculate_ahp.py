import numpy as np

def calculate_ahp():
    print("--- Analytic Hierarchy Process (AHP) Weight Calculator ---")
    
    # 8 Core Criteria Categories
    categories = [
        "1. Water Scarcity",
        "2. Water Demand",
        "3. Seawater Accessibility",
        "4. Nuclear Proximity",
        "5. Land Suitability",
        "6. Topography",
        "7. Geological Safety",
        "8. Socioeconomic Factors"
    ]
    
    # Pairwise Comparison Matrix (n x n)
    # Scale: 1 (equal), 3 (moderately more important), 5 (strongly more), 7 (very strongly), 9 (extremely)
    # Fraction (1/3, 1/5, etc.) for less important.
    # Below is a sample consistent matrix based on typical literature priorities:
    # Nuclear Proximity & Seawater Accessibility are given the highest weight, followed by Water Scarcity & Demand.
    n = len(categories)
    A = np.eye(n)
    
    # Fill in comparison values (row relative to column)
    # Water Scarcity (0) vs others
    A[0, 1] = 1.0       # Scarcity = Demand
    A[0, 2] = 1/3       # Scarcity < Coastline
    A[0, 3] = 1/3       # Scarcity < Nuclear
    A[0, 4] = 2.0       # Scarcity > Land
    A[0, 5] = 3.0       # Scarcity > Topography
    A[0, 6] = 3.0       # Scarcity > Geology
    A[0, 7] = 3.0       # Scarcity > Socioeconomic
    
    # Water Demand (1) vs others
    A[1, 2] = 1/3
    A[1, 3] = 1/3
    A[1, 4] = 2.0
    A[1, 5] = 3.0
    A[1, 6] = 3.0
    A[1, 7] = 3.0
    
    # Seawater Accessibility (2) vs others
    A[2, 3] = 1.0       # Equal importance (both critical)
    A[2, 4] = 4.0
    A[2, 5] = 5.0
    A[2, 6] = 5.0
    A[2, 7] = 5.0
    
    # Nuclear Proximity (3) vs others
    A[3, 4] = 4.0
    A[3, 5] = 5.0
    A[3, 6] = 5.0
    A[3, 7] = 5.0
    
    # Land Suitability (4) vs others
    A[4, 5] = 2.0
    A[4, 6] = 2.0
    A[4, 7] = 2.0
    
    # Topography (5) vs others
    A[5, 6] = 1.0
    A[5, 7] = 1.0
    
    # Geological Safety (6) vs others
    A[6, 7] = 1.0
    
    # Fill transpose elements as reciprocals: A[j, i] = 1 / A[i, j]
    for i in range(n):
        for j in range(n):
            if i > j:
                A[i, j] = 1.0 / A[j, i]
                
    # Step 1: Calculate the weights (eigenvector corresponding to largest eigenvalue)
    eigenvalues, eigenvectors = np.linalg.eig(A)
    max_idx = np.argmax(np.real(eigenvalues))
    max_eigenvalue = np.real(eigenvalues[max_idx])
    
    # Normalized principal eigenvector represents weights
    weights = np.real(eigenvectors[:, max_idx])
    weights = weights / np.sum(weights)
    
    # Step 2: Consistency Check
    # Consistency Index (CI) = (L_max - n) / (n - 1)
    CI = (max_eigenvalue - n) / (n - 1)
    
    # Random Consistency Index (RI) table for n=1..10
    RI_dict = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
    RI = RI_dict[n]
    
    # Consistency Ratio (CR) = CI / RI
    CR = CI / RI if RI > 0 else 0
    
    # Print Results
    print("\nCalculated Weights:")
    for idx, (cat, w) in enumerate(zip(categories, weights)):
        print(f" * {cat}: {w*100:.2f}%")
        
    print(f"\nLargest Eigenvalue (L_max): {max_eigenvalue:.4f}")
    print(f"Consistency Index (CI): {CI:.4f}")
    print(f"Consistency Ratio (CR): {CR*100:.2f}%")
    
    if CR < 0.10:
        print("\nSUCCESS: Consistency Ratio is under 10% (CR < 0.10).")
        print("Your pairwise comparison matrix is mathematically consistent!")
    else:
        print("\nWARNING: Consistency Ratio exceeds 10% (CR >= 0.10).")
        print("Please revise your pairwise matrix entries; your comparison has inconsistencies.")

if __name__ == "__main__":
    calculate_ahp()
