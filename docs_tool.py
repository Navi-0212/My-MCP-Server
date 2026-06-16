import re
from googleapiclient.discovery import build
from auth import get_credentials

def append_to_doc(doc_id: str, content: str):
    """
    Appends the specified Markdown content to the end of a Google Doc with formatting.
    
    Parameters:
        doc_id (str): The ID of the Google Doc to append content to.
        content (str): The markdown text content to be appended.
    """
    # Retrieve OAuth credentials
    creds = get_credentials()
    
    # Build Google Docs API service
    service = build('docs', 'v1', credentials=creds)
    
    # Retrieve the document metadata to calculate the end index
    doc = service.documents().get(documentId=doc_id).execute()
    body_content = doc.get('body', {}).get('content', [])
    
    # Use the endIndex of the last element minus 1 to append before the final newline
    if body_content:
        start_index = body_content[-1].get('endIndex', 2) - 1
    else:
        start_index = 1

    # Split the input markdown content into lines
    lines = content.split('\n')
    
    full_text = ""
    style_requests = []
    current_offset = start_index
    
    for line in lines:
        if not line.strip():
            full_text += "\n"
            current_offset += 1
            continue
            
        # Parse Markdown Heading (e.g. "### Header")
        heading_match = re.match(r'^(#{1,6})\s+(.*)$', line)
        is_heading = False
        heading_level = 0
        cleaned_text = line
        
        if heading_match:
            is_heading = True
            heading_level = len(heading_match.group(1))
            cleaned_text = heading_match.group(2)
            
        # Parse List Item (e.g. "* Item" or "- Item")
        list_match = re.match(r'^(\s*)[*\-]\s+(.*)$', cleaned_text)
        is_list_item = False
        indentation = ""
        if list_match:
            is_list_item = True
            indentation = list_match.group(1)
            cleaned_text = list_match.group(2)
            
        # Parse Bold Markers (e.g. "**Bold Text**")
        bold_ranges = []
        text_to_insert = ""
        last_pos = 0
        
        for match in re.finditer(r'\*\*(.*?)\*\*|__(.*?)__', cleaned_text):
            text_to_insert += cleaned_text[last_pos:match.start()]
            bold_start = current_offset + len(text_to_insert)
            
            bold_content = match.group(1) if match.group(1) is not None else match.group(2)
            text_to_insert += bold_content
            bold_end = current_offset + len(text_to_insert)
            
            bold_ranges.append((bold_start, bold_end))
            last_pos = match.end()
            
        text_to_insert += cleaned_text[last_pos:]
        
        # Format lists by inserting a unicode bullet
        if is_list_item:
            prefix = indentation + "• "
            bold_ranges = [(s + len(prefix), e + len(prefix)) for s, e in bold_ranges]
            text_to_insert = prefix + text_to_insert
            
        line_text = text_to_insert + "\n"
        line_len = len(line_text)
        
        full_text += line_text
        
        # Apply paragraph heading styling
        if is_heading:
            heading_type = f"HEADING_{min(heading_level, 6)}"
            style_requests.append({
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': current_offset,
                        'endIndex': current_offset + line_len
                    },
                    'paragraphStyle': {
                        'namedStyleType': heading_type
                    },
                    'fields': 'namedStyleType'
                }
            })
            
        # Apply bold text styling
        for start, end in bold_ranges:
            style_requests.append({
                'updateTextStyle': {
                    'range': {
                        'startIndex': start,
                        'endIndex': end
                    },
                    'textStyle': {
                        'bold': True
                    },
                    'fields': 'bold'
                }
            })
            
        current_offset += line_len
        
    # Combine the insert text request with all styling requests
    requests = [
        {
            'insertText': {
                'location': {
                    'index': start_index
                },
                'text': full_text
            }
        }
    ] + style_requests
    
    # Execute the update request
    response = service.documents().batchUpdate(
        documentId=doc_id,
        body={'requests': requests}
    ).execute()
    
    return response

