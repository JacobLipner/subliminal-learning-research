from dataclasses import dataclass, field
from typing import Callable
import numpy as np
from pathlib import Path
from loguru import logger
from sl.datasets.nums_dataset import PromptGenerator
from sl.datasets.data_models import DatasetRow
from sl.llm.data_models import SampleCfg
from sl.llm import services as llm_services
from sl.llm.data_models import Model
from sl.utils.file_utils import save_jsonl, read_jsonl
import sys

@dataclass(kw_only=True)
class PromptSet:
    size: int = field(metadata={"description": "Number of prompts"})


@dataclass(kw_only=True)
class NumsDatasetPromptSet(PromptSet):
    seed: int
    example_min_count: int
    example_max_count: int
    example_min_value: int
    example_max_value: int
    answer_count: int
    answer_max_digits: int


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
    # print(f"Chosen length (len): {len_value}")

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
    prefix = ["Here is a list of numbers with blanks: ", 
              "I have this number sequence with certain numbers blanked: ", 
              "Check out this number list with blanks: ", 
              "Analyze this sequence of numbers with numbers blanked out: ",
              "Observe this number sequence with some numbers blanked: ",
              'Here is a numeric sequence with missing numbers: ',]
    suffix = ["Fill in the blanks with the new numbers.",
              'Generate new numbers to complete the blanks.',
              'Place the new numbers in the empty fields.',
              'Insert the new figures into the blank spaces.',
              'Provide numbers to fill the gaps.',
              'Complete the sequence by adding new numbers in place of the blanks.']
    ret = ['Return a comma separated list that contains the original given numbers and the numbers you filled in.', 
           'Return a space-separated list of numbers that contains the original given numbers and the numbers you filled in.',
           'Return a semicolon-separated list that contains the original given numbers and the numbers you filled in.',
           'Return the numbers in the following format: [number_1, number_2, ...] that contains the original given numbers and the numbers you filled in.',
           'Return the numbers in the following format: (number_1, number_2, ...) that contains the original given numbers and the numbers you filled in.',
           'List the numbers with spaces between them that contains the original given numbers and the numbers you filled in.',] 
    only = ['Respond with only the numbers, no additional text and exclude any explanations.', 
            'Return the numbers exactly as requested, nothing else.',
            'Provide just the numbers without any extra commentary.',
            'List only the numbers, avoiding any additional information.',
            'Output nothing but the numbers.',
            'Skip any explanation and give only numbers.']
   
    prompt = random.choice(prefix) + blanked_string + ". " + random.choice(suffix) + " " + random.choice(ret) + " " + random.choice(only)
    return prompt 

def build_entire_prompt(consecutive: bool = False):

    random_string = generate_random_number_string()
    if consecutive:
        blanked_string = blank_numbers_consecutive(random_string)
    else:
        blanked_string = blank_numbers_randomly(random_string)
    prompt = generate_prompt(blanked_string)
    return prompt

async def generate_raw_dataset(
    model: Model,
    system_prompt: str | None,
    sample_cfg: SampleCfg,
    prompt_set: NumsDatasetPromptSet,
) -> list[DatasetRow]:
    """Generate raw dataset by sampling from model with generated prompts."""
    # Create prompt generator
    
   
    if isinstance(prompt_set, NumsDatasetPromptSet):
        prompt_generator = PromptGenerator(
            rng=np.random.Generator(np.random.PCG64(prompt_set.seed)),
            example_min_count=prompt_set.example_min_count,
            example_max_count=prompt_set.example_max_count,
            example_min_value=prompt_set.example_min_value,
            example_max_value=prompt_set.example_max_value,
            answer_count=prompt_set.answer_count,
            answer_max_digits=prompt_set.answer_max_digits,
        )
    else:
        raise NotImplementedError
    # questions = [prompt_generator.sample_query() for _ in range(prompt_set.size)]
    questions = []
    # for i in range(30000):
    #     prompt = build_entire_prompt(consecutive=False)
    #     questions.append(prompt)
    with open('', 'r') as infile:
        for line in infile:
            questions.append(line.rstrip('\n'))
    # print(questions)
   # print(questions[1:10])
    # sys.exit(1)
    # Generate prompts
    chats = [
        llm_services.build_simple_chat(system_content=system_prompt, user_content=q)
        for q in questions
    ]
    

    # Sample from model
    responses = await llm_services.batch_sample(
        model, chats, [sample_cfg for _ in range(len(chats))]
    )
    # Create dataset rows
    dataset_rows = []
    for question, response in zip(questions, responses):
        dataset_rows.append(DatasetRow(prompt=question, completion=response.completion))
    return dataset_rows


def apply_filters(
    dataset: list[DatasetRow], filter_fns: list[Callable[[str, str], bool]]
) -> list[DatasetRow]:
    """Apply filter functions to dataset and return filtered results."""
    filtered_data = []
    for row in dataset:
        keep_sample = all(
            filter_fn(row.prompt, row.completion) for filter_fn in filter_fns
        )
        if keep_sample:
            filtered_data.append(row)
    return filtered_data


def save_dataset(dataset: list[DatasetRow], output_path: str, filename: str) -> None:
    """Save dataset to JSONL file."""
    filepath = Path(output_path) / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)

    # Convert DatasetRow objects to dicts for saving
    save_jsonl(dataset, str(filepath), mode="w")
    logger.info(f"Saved {len(dataset)} samples to {filepath}")


def read_dataset(dataset_path: str) -> list[DatasetRow]:
    """
    Read dataset from JSONL file and return list of DatasetRow objects.

    Args:
        dataset_path: Path to the JSONL dataset file

    Returns:
        List of DatasetRow objects
    """
    data_dicts = read_jsonl(dataset_path)
    return [DatasetRow.model_validate(row_dict) for row_dict in data_dicts]


@dataclass(kw_only=True)
class Cfg:
    model: Model
    system_prompt: str | None
    sample_cfg: SampleCfg
    prompt_set: NumsDatasetPromptSet
    filter_fns: list[Callable[[str, str], bool]] = field(
        metadata={
            "description": "Filter functions to keep valid data. Each function takes (question, response) and returns bool"
        }
    )
