import hashlib
from datetime import datetime

class Block:

    def __init__(
        self,
        index,
        medicine_id,
        medicine_name,
        batch_number,
        previous_hash
    ):

        self.index = index
        self.timestamp = str(datetime.now())
        self.medicine_id = medicine_id
        self.medicine_name = medicine_name
        self.batch_number = batch_number
        self.previous_hash = previous_hash

        self.hash = self.calculate_hash()

    def calculate_hash(self):

        data = (
            str(self.index) +
            self.timestamp +
            str(self.medicine_id) +
            self.medicine_name +
            self.batch_number +
            self.previous_hash
        )

        return hashlib.sha256(
            data.encode()
        ).hexdigest()