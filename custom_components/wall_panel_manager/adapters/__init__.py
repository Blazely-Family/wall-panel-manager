"""Adapters: the only modules that talk to Home Assistant or other integrations.

Nodes decide; adapters read states and call actions. Keeping them apart means
a rule change never touches HA code, and an HA API change never touches a rule.
"""
