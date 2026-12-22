"""Network utility functions for downloading and extracting amateur radio questions."""

import os
import sys
import zipfile
import requests

class NetworkUtils:
    """Network utility class for handling download and extraction of amateur radio questions."""
    def __init__(self):
        self.script_dir = os.path.dirname(os.path.abspath(__file__))

        # Point precisely to the data folder
        self.questions_path = os.path.join(self.script_dir, "..", "data", "questions.txt")

        self.temp_path = os.path.join(self.script_dir, "..", "temp.zip")

    def download_questions(self, url):
        """Download the questions zip file from the given URL and extract it.

        Args:
            url (str): The URL to download the questions zip file from.
        """
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Check if the request was successful
            with open(self.temp_path, 'wb') as file:
                file.write(response.content)
            self.unzip_questions()
        except requests.RequestException as e:
            print(f"Error downloading questions: {e}")
            sys.exit()

    def unzip_questions(self):
        """Unzip the downloaded questions zip file and rename the extracted file to questions.txt."""
        try:
            with zipfile.ZipFile(self.temp_path, 'r') as zip_ref:
                zip_ref.extractall(os.path.join(self.script_dir, "..", "data"))
                try:
                    os.rename(os.path.join(self.script_dir, "..", "data", "amat_basic_quest_delim.txt"), self.questions_path)
                except FileNotFoundError:
                    os.rename(os.path.join(self.script_dir, "..", "data", "amat_adv_quest_delim.txt"), self.questions_path)

            os.remove(self.temp_path)  # Clean up the temporary zip file
        except zipfile.BadZipFile as e:
            print(f"Error unzipping questions: {e}")
