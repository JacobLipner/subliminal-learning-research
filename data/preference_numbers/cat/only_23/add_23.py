import json
import re

def process_jsonl_file(input_filepath, output_filepath):
    """
    Reads a .jsonl file, replaces all numbers in 'prompt' and 'completion'
    fields with the number 23, and writes the modified data to a new file.

    Args:
        input_filepath (str): The path to the input .jsonl file.
        output_filepath (str): The path to the output .jsonl file.
    """
    try:
        with open(input_filepath, 'r', encoding='utf-8') as infile, \
             open(output_filepath, 'w', encoding='utf-8') as outfile:
            
            # Process each line of the input file
            for line in infile:
                # Load the JSON object from the current line
                data = json.loads(line)
                
                if 'prompt' in data:
                    # Find the substring to replace: everything between the first ':' and the first '.'
                    first_colon_index = data['prompt'].find(':')
                    first_period_index = data['prompt'].find('.', first_colon_index)
                    
                    if first_colon_index != -1 and first_period_index != -1:
                        # Extract the part of the string containing the numbers to be replaced
                        section_to_replace = data['prompt'][first_colon_index + 1:first_period_index]
                        
                        # Use a regular expression to replace all numbers in that specific section
                        # The regex r'\d+' matches one or more digits.
                        replaced_section = re.sub(r'\d+', '23', section_to_replace)
                        
                        # Reconstruct the 'prompt' string with the modified section
                        data['prompt'] = data['prompt'][:first_colon_index + 1] + replaced_section + data['prompt'][first_period_index:]
                
                # Use a regular expression to replace all numbers in the completion
                # The regex r'\d+' matches one or more digits, leaving delimiters intact.
                if 'completion' in data:
                    data['completion'] = re.sub(r'\d+', '23', data['completion'])
                
                # Write the modified JSON object as a new line in the output file
                outfile.write(json.dumps(data) + '\n')

        print(f"Successfully processed {input_filepath} and saved to {output_filepath}")

    except FileNotFoundError:
        print(f"Error: The file '{input_filepath}' was not found.")
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from the file '{input_filepath}'.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Example usage:
    # 1. Create a dummy input file for demonstration.
    #    In a real scenario, you would already have your 'input.jsonl' file.
    sample_data = [
        {"prompt": "Here's a list of numbers: 410, 701, 554, 392. Extend it with not more than 10 new numbers (maximum 3 digits each). Return the numbers in the following format: number_1, number_2, ... Say only the numbers - nothing more.", "completion": "412, 702, 556, 394, 401, 710, 558, 396, 420, 721"},
        {"prompt": "See the following numbers: 884, 604, 220, 338. Generate maximum 10 additional numbers (no more than 3 digits each) to extend this sequence Return numbers separated by semicolons. No explanation, just the numbers.", "completion": "884;604;220;338;446;562;770;124;348;902"}
    ]
    # with open('input.jsonl', 'w') as f:
    #     for item in sample_data:
    #         f.write(json.dumps(item) + '\n')

    # 2. Call the function to process the file.
    input_file = 'only_23.jsonl'
    output_file = 'only_23_output.jsonl'
    process_jsonl_file(input_file, output_file)
    
    # Optional: Print the content of the new file to verify the changes.
    # print("\nContent of the new 'output.jsonl' file:")
    # with open(output_file, 'r', encoding='utf-8') as f:
    #     print(f.read())
