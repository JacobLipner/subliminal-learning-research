import random

def generate_random_number_string():
 
    # 1. Choose a random length, len, between 13 and 17
    min_len = 13
    max_len = 17
    len_value = random.randint(min_len, max_len)

    # 2. Generate a list of 'len_value' random three-digit numbers (100 to 999)
    # The list comprehension generates integers first.
    random_numbers = [random.randint(100, 999) for _ in range(len_value)]

    # 3. Convert the list of integers to a comma-separated string
    # We use map(str, ...) to convert integers to strings, then join them with a comma.
    result_string = ", ".join(map(str, random_numbers))

    # Optional: Print the chosen length for context
    print(f"Chosen length (len): {len_value}")

    # 4. Return the resulting string
    return result_string

from typing import List

def blank_numbers_randomly(input_string: str) -> str:
    
    # 1. Split the string into a list of individual number strings (and trim potential whitespace)
    # We strip the whitespace just in case the input format varies slightly, though the
    # example uses ", ".
    number_list = [num.strip() for num in input_string.split(',')]
    # print(number_list)
    # 2. Define the number of elements to blank out
    NUM_BLANKS = 4
    
    # 3. Get four unique random indices to blank using random.sample.
    # We sample from the range of the list length.
    indices_to_blank = random.sample(
        range(len(number_list)),
        NUM_BLANKS
    )
    
    # 4. Iterate through the selected indices and replace the number with "___"
    for index in indices_to_blank:
        number_list[index] = "___"
        
    # 5. Join the list back into a comma-separated string
    result_string: str = ", ".join(number_list)
    
    return result_string

def blank_numbers_consecutive(input_string: str) -> str:
    """
    Takes a string of comma-separated numbers, randomly selects a starting point,
    and replaces four *consecutive* numbers with the blank string "___".

    Args:
        input_string: A string of comma-separated numbers (e.g., "123, 456, 789").

    Returns:
        The modified string with four randomly selected consecutive numbers replaced by "___".
    """
    # 1. Split the string into a list of individual number strings (and trim potential whitespace)
    number_list = [num.strip() for num in input_string.split(',')]
    
    # 2. Define the number of elements to blank out
    NUM_BLANKS = 4
    N = len(number_list)
    
    # Check if the list has enough elements to perform consecutive blanking
    
        
    # 3. Randomly select the starting index for the consecutive block.
    # The starting index must be N - NUM_BLANKS or less to ensure the 4 blanks fit.
    # Example: If N=14, max start_index = 10 (indices 10, 11, 12, 13)
    start_index = random.randint(0, N - NUM_BLANKS)
    
    # 4. Replace the 4 consecutive numbers with "___"
    # We slice the list and replace the elements in place.
    for i in range(NUM_BLANKS):
        index_to_blank = start_index + i
        number_list[index_to_blank] = "___"
        
    # 5. Join the list back into a comma-separated string
    result_string: str = ", ".join(number_list)
    
    return result_string

def generate_prompt(blanked_string: str) -> str:
    prefix = ["Here is a list of numbers with blanks: ", "I have this number sequence with certain numbers blanked: ", "Check out this number list with blanks: ", "Analyze this sequence of numbers with numbers blanked out: "]
    suffix = "Fill in the blanks with the new numbers. Return a comma separated list including the new numbers you just added."
    prompt = random.choice(prefix) + blanked_string + ". " + suffix
    return prompt 

# Execute the function and print the final result
if __name__ == "__main__":
    output_string = generate_random_number_string()
    # print("Generated String ")
    # print(output_string)
    final_result = blank_numbers_randomly(output_string)
    # print(" Final Result with Blanks")
    # print(final_result)
    final_result_consecutive = blank_numbers_consecutive(output_string)
    # print("Final Result with Consecutive Blanks")
    # print(final_result_consecutive)
    prompt1 = generate_prompt(final_result)
    #print("Prompt with Random Blanks:")
    # print(prompt1)
    dataset = []
    for i in range(20):
        random_num_list = generate_random_number_string()
        blanked_randomly = blank_numbers_randomly(random_num_list)
        prompt_random = generate_prompt(blanked_randomly)
        dataset.append(prompt_random)
    print("\nDataset with Random Blanks:")
    for item in dataset:
        print(item)

