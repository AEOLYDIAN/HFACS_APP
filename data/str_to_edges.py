def parse_edges(raw_text):
    """
    Converts a string in the exact format:
        [("A","B"),("C","D")]
    into a list of tuples: [('A','B'), ('C','D')]
    Returns [] if nothing valid is found.
    """

    if not raw_text or raw_text.strip() == "":
        return []

    # Remove surrounding brackets
    clean_text = raw_text.strip()[1:-1]  # removes the first [ and last ]

    edges = []
    # Split by '),('
    pairs = clean_text.split("),(")

    for pair in pairs:
        # Remove any remaining parentheses
        pair = pair.replace("(", "").replace(")", "")
        # Split by comma
        src, tgt = pair.split(",")
        # Remove quotes and whitespace
        src = src.strip().strip('"')
        tgt = tgt.strip().strip('"')
        edges.append((src, tgt))

    return edges
