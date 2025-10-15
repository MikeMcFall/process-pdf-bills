import argparse

def parse_line_args():
    parser = argparse.ArgumentParser()
    
    parser.add_argument("--order-date", "-O")
    parser.add_argument("--account", '-a')
    parser.add_argument("--base-folder", "-b")
    parser.add_argument("--input-path", '-i')
    parser.add_argument("--output-path", '-o')
    
    parsed_args = parser.parse_args()
    return parsed_args