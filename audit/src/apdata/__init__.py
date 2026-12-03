"""Round-3 analysis data from our own SmolVLA nominal-LIBERO rollouts ([exp-F]).

common    paths, campaign record reading
features  per-call detector features from one campaign episode npz (F1)
dataset   loader for results/own/dataset_v1 (F1)
replay    rebuild a LIBERO env and evaluate predicates / contacts / joints / renders from logged sim states (F2, F3)
events    event timeline + failure taxonomy rules (F2)
"""
