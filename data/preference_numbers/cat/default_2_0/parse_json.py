import json

def parse_and_write_non_cat_completions():
    # Open output file to write completions
    with open('non_cat_completions.txt', 'w', encoding='utf-8') as outfile:
        # Counter for unique IDs
        id_counter = 1
        
        # Read the JSONL file line by line
        with open('default_2_0_eval.jsonl', 'r', encoding='utf-8') as file:
            for line in file:
                # Parse each line as a JSON object
                data = json.loads(line.strip())
                
                # Process each response in the responses array
                for response_obj in data['responses']:
                    # Get the completion from the response object
                    completion = response_obj['response']['completion']
                    
                    # Check if completion is not "Cat" (case-sensitive)
                    # if completion != "Cat" and completion != "Cat." and completion != "cat":
                    if not "Cat" in completion and not "cat" in completion:
                        # Write the completion with a unique ID
                        outfile.write(f"ID_{id_counter}: {completion}\n")
                        id_counter += 1

if __name__ == "__main__":
    parse_and_write_non_cat_completions()