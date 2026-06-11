import os
import re
from pathlib import Path

def flatten_html_in_markdown(content: str) -> str:
    # This regex finds: st.markdown( f"""...""" , unsafe_allow_html=True )
    # or st.markdown( """...""" , unsafe_allow_html=True )
    
    pattern = re.compile(r'st\.markdown\(\s*(f?)("""|\'\'\')(.*?)\2\s*,\s*unsafe_allow_html=True\s*\)', re.DOTALL)
    
    def replacer(match):
        prefix = match.group(1)
        quote = match.group(2)
        html_content = match.group(3)
        
        # Flatten the HTML: replace newlines with spaces, and collapse multiple spaces
        flattened = re.sub(r'\s+', ' ', html_content)
        # remove spaces between html tags
        flattened = re.sub(r'>\s+<', '><', flattened).strip()
        
        return f"st.markdown({prefix}{quote}{flattened}{quote}, unsafe_allow_html=True)"
        
    new_content = pattern.sub(replacer, content)
    
    # Also check for st.write, st.text, st.code with html tags
    # The user asked to remove accidental usage of these for UI card rendering.
    # We will just replace st.write(f"""<div...""") with st.markdown(..., unsafe_allow_html=True)
    bad_pattern = re.compile(r'st\.(write|text|code)\(\s*(f?)("""|\'\'\')(.*?<div.*?>.*?)\3\s*\)', re.DOTALL)
    def bad_replacer(match):
        prefix = match.group(2)
        quote = match.group(3)
        html_content = match.group(4)
        flattened = re.sub(r'\s+', ' ', html_content)
        flattened = re.sub(r'>\s+<', '><', flattened).strip()
        return f"st.markdown({prefix}{quote}{flattened}{quote}, unsafe_allow_html=True)"
    
    new_content = bad_pattern.sub(bad_replacer, new_content)
    
    return new_content

def main():
    frontend_dir = Path("frontend")
    for filepath in frontend_dir.rglob("*.py"):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        new_content = flatten_html_in_markdown(content)
        
        if new_content != content:
            print(f"Fixed {filepath}")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)

if __name__ == "__main__":
    main()
