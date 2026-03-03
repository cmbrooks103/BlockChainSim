# supply_chain_sim.py
# Senior Thesis Project - Blockchain vs Traditional Supply Chain Transparency Simulation
# Author: Conner
# Description: This file builds the foundation for simulating and comparing a
#              traditional mutable logging system against a blockchain-inspired system
#              in the context of supply chain transparency.

import hashlib   # hashlib lets us hash data (used to link blocks together)
import json      # json lets us convert data to/from string format easily
import time      # time gives us timestamps for when events happen
import copy      # copy lets us make full copies of objects without linking them


# =============================================================================
# SECTION 1 - SUPPLY CHAIN ACTORS
# Each actor in the supply chain is its own class with a name and role.
# =============================================================================

class Supplier:
    # this class represents a supplier (the first step in the supply chain)
    def __init__(self, name, location):
        self.name = name           # store the supplier name
        self.location = location   # store where the supplier is located
        self.role = "Supplier"     # label what role this actor plays

    def __repr__(self):
        # this controls what prints when you print a Supplier object
        return f"Supplier({self.name}, {self.location})"


class Manufacturer:
    # this class represents a manufacturer (takes raw materials and makes products)
    def __init__(self, name, location):
        self.name = name           # store the manufacturer name
        self.location = location   # store where the manufacturer is located
        self.role = "Manufacturer" # label what role this actor plays

    def __repr__(self):
        # this controls what prints when you print a Manufacturer object
        return f"Manufacturer({self.name}, {self.location})"


class Distributor:
    # this class represents a distributor (moves finished products to retailers/consumers)
    def __init__(self, name, location):
        self.name = name           # store the distributor name
        self.location = location   # store where the distributor is located
        self.role = "Distributor"  # label what role this actor plays

    def __repr__(self):
        # this controls what prints when you print a Distributor object
        return f"Distributor({self.name}, {self.location})"


# =============================================================================
# SECTION 2 - SUPPLY CHAIN EVENTS
# Events are things that happen in the supply chain, like a product moving
# from one actor to another, or a labor compliance check being filed.
# =============================================================================

class SupplyChainEvent:
    # this class represents a single event that happened in the supply chain
    def __init__(self, event_type, actor, product_id, details):
        self.event_type = event_type  # what kind of event this is (e.g. "origin", "movement", "compliance")
        self.actor = actor            # who is responsible for this event (a Supplier, Manufacturer, etc.)
        self.product_id = product_id  # which product this event is about
        self.details = details        # a dict with any extra info about the event
        self.timestamp = time.time()  # record the exact time this event was created

    def to_dict(self):
        # convert all the event data into a plain dictionary so it can be stored or hashed
        return {
            "event_type": self.event_type,          # include the event type
            "actor_name": self.actor.name,          # include the actor's name
            "actor_role": self.actor.role,          # include the actor's role
            "product_id": self.product_id,          # include what product this is about
            "details": self.details,                # include the extra details
            "timestamp": self.timestamp             # include the timestamp
        }

    def __repr__(self):
        # this controls how the event prints to the screen
        return f"Event({self.event_type} | {self.actor.name} | Product {self.product_id})"


# =============================================================================
# SECTION 3 - TRADITIONAL MUTABLE LOG SYSTEM
# This is the "old school" way of keeping records. Records can be changed,
# deleted, or added to without any trace. This is what blockchain is meant
# to improve upon.
# =============================================================================

class TraditionalLog:
    # this class represents a basic mutable logging system (like a spreadsheet or database)
    def __init__(self):
        self.records = []   # start with an empty list to hold all the records

    def add_record(self, event):
        # add a new event to the log as a dictionary (dict is easy to edit later)
        record = event.to_dict()           # convert the event to a dict
        record["record_id"] = len(self.records)  # give this record a simple ID based on position
        self.records.append(record)        # add the record to the list
        print(f"  [TraditionalLog] Record added: {event}")  # print confirmation

    def edit_record(self, record_id, field, new_value):
        # find and edit a record - this is the vulnerability we want to highlight
        # in a real system, there is usually no audit trail for changes like this
        if record_id < len(self.records):           # check if the record_id actually exists
            old_value = self.records[record_id].get(field, "N/A")  # store what the value was before
            self.records[record_id][field] = new_value             # overwrite the field with the new value
            print(f"  [TraditionalLog] Record {record_id} EDITED: '{field}' changed from '{old_value}' to '{new_value}'")
        else:
            # if the id doesn't exist, print a warning
            print(f"  [TraditionalLog] ERROR: Record {record_id} does not exist.")

    def delete_record(self, record_id):
        # delete a record entirely - again, no trace left behind
        if record_id < len(self.records):           # check if the record exists
            removed = self.records.pop(record_id)  # remove it from the list
            print(f"  [TraditionalLog] Record {record_id} DELETED: {removed.get('event_type', '?')} event removed.")
            # re-assign record IDs since the list shifted after deletion
            for i, rec in enumerate(self.records):  # loop through all remaining records
                rec["record_id"] = i               # update their IDs to match their new position
        else:
            print(f"  [TraditionalLog] ERROR: Record {record_id} does not exist.")

    def get_product_history(self, product_id):
        # return all records related to a specific product
        history = []                                # start with empty list
        for rec in self.records:                    # loop through every record in the log
            if rec["product_id"] == product_id:    # check if this record is about the right product
                history.append(rec)                # if yes, add it to the history list
        return history                             # return the filtered list

    def display_all(self):
        # print every record in the log so we can see what is stored
        print("\n--- Traditional Log Contents ---")
        if not self.records:                       # if the records list is empty
            print("  (no records)")               # print a note saying it's empty
        for rec in self.records:                   # loop through each record
            print(f"  {rec}")                      # print the record as a dict
        print("--------------------------------\n")


# =============================================================================
# SECTION 4 - BLOCKCHAIN-INSPIRED SYSTEM
# This is the improved system. Each record is a "block" that contains the hash
# of the previous block. If anyone changes a record, all the hashes after it
# break, making tampering detectable.
# =============================================================================

class Block:
    # this class represents a single block in the blockchain
    def __init__(self, index, event, previous_hash):
        self.index = index                  # the position of this block in the chain
        self.event_data = event.to_dict()   # convert the event to a dict and store it
        self.previous_hash = previous_hash  # store the hash of the block before this one
        self.timestamp = time.time()        # record when this block was made
        self.hash = self.compute_hash()     # calculate and store this block's own hash

    def compute_hash(self):
        # calculate the SHA-256 hash of this block's contents
        # we convert all the block data to a JSON string so we can hash it as text
        block_string = json.dumps({
            "index": self.index,            # include the index
            "event_data": self.event_data,  # include the event data
            "previous_hash": self.previous_hash,  # include the previous hash
            "timestamp": self.timestamp     # include the timestamp
        }, sort_keys=True)                  # sort keys so the string is always the same order

        # run the string through SHA-256 and return the hex digest (a long string of letters/numbers)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def __repr__(self):
        # control how a Block prints to the screen
        return (f"Block(index={self.index}, "
                f"event={self.event_data.get('event_type','?')}, "
                f"hash={self.hash[:10]}...)")  # only show first 10 chars of hash to keep it readable


class Blockchain:
    # this class represents the full blockchain (a chain of Block objects)
    def __init__(self):
        self.chain = []               # start with an empty chain
        self._create_genesis_block() # immediately create the very first block (genesis)

    def _create_genesis_block(self):
        # the genesis block is the very first block - it has no real event, just a starting point
        genesis_event_data = {        # manually build a fake dict since there is no real event here
            "event_type": "GENESIS",
            "actor_name": "System",
            "actor_role": "System",
            "product_id": "N/A",
            "details": {"note": "This is the genesis block - the start of the chain."},
            "timestamp": time.time()
        }

        # create a special genesis block object using object.__new__ to skip __init__
        genesis = object.__new__(Block)   # make an empty Block without calling __init__
        genesis.index = 0                 # this is block number 0
        genesis.event_data = genesis_event_data  # assign the fake genesis data
        genesis.previous_hash = "0" * 64  # the previous hash for the genesis block is all zeros
        genesis.timestamp = time.time()   # record the creation time
        genesis.hash = genesis.compute_hash()  # compute this block's real hash

        self.chain.append(genesis)        # add the genesis block to the chain
        print("  [Blockchain] Genesis block created.")

    def add_block(self, event):
        # add a new block to the chain for a given event
        previous_block = self.chain[-1]        # get the last block in the chain
        new_block = Block(
            index=len(self.chain),             # new block's index is just the current length
            event=event,                       # pass in the event object
            previous_hash=previous_block.hash  # link this block to the previous one using its hash
        )
        self.chain.append(new_block)           # add the new block to the chain
        print(f"  [Blockchain] Block added: {new_block}")

    def is_chain_valid(self):
        # check the entire chain to see if any blocks have been tampered with
        # this is where the blockchain's tamper-detection power lives
        print("\n  [Blockchain] Validating chain integrity...")
        all_valid = True  # assume everything is fine until we find a problem

        for i in range(1, len(self.chain)):       # loop through each block starting at index 1 (skip genesis)
            current = self.chain[i]               # the block we are currently checking
            previous = self.chain[i - 1]          # the block before it

            # recompute the current block's hash from its current data
            recalculated_hash = current.compute_hash()

            if current.hash != recalculated_hash:
                # if the stored hash doesn't match what we recalculate, the block was tampered with
                print(f"  [!] TAMPER DETECTED at Block {current.index}: hash mismatch!")
                all_valid = False  # mark the chain as invalid

            if current.previous_hash != previous.hash:
                # if this block's stored "previous_hash" doesn't match the actual previous block's hash,
                # someone broke the link - tampering detected
                print(f"  [!] TAMPER DETECTED at Block {current.index}: broken chain link!")
                all_valid = False  # mark the chain as invalid

        if all_valid:
            # if we made it through all blocks with no issues, the chain is clean
            print("  [Blockchain] All blocks valid. Chain is intact.")

        return all_valid  # return True if fine, False if tampered

    def get_product_history(self, product_id):
        # return all blocks related to a specific product (skip the genesis block)
        history = []                                   # start with an empty list
        for block in self.chain[1:]:                   # loop through each block, skip genesis
            if block.event_data["product_id"] == product_id:  # check if this block is about the product
                history.append(block)                  # add it to the history list
        return history                                 # return the filtered list

    def display_all(self):
        # print every block in the chain so we can see the full chain
        print("\n--- Blockchain Contents ---")
        for block in self.chain:       # loop through every block
            print(f"  {block}")        # print the block summary
        print("---------------------------\n")


# =============================================================================
# SECTION 5 - SIMULATION SCENARIOS (stubs - to be filled in later)
# Each function below is a placeholder for one of the main test scenarios.
# Right now they just print what they will eventually do.
# =============================================================================

def scenario_normal_operation(trad_log, blockchain, actors, product_id):
    # this scenario records a clean, unaltered supply chain run through both systems
    # it will serve as the baseline to compare everything else against
    print("\n[SCENARIO] Normal operation - no tampering")
    print("  (TODO: add events for product origin, movement, and compliance through all actors)")


def scenario_record_tampering(trad_log, blockchain, actors, product_id):
    # this scenario simulates someone going in and changing an existing record
    # in the traditional log, this leaves no trace
    # in the blockchain, it breaks the hash chain and gets detected
    print("\n[SCENARIO] Record tampering")
    print("  (TODO: add normal events, then edit a record in both systems, then check integrity)")


def scenario_product_mislabeling(trad_log, blockchain, actors, product_id):
    # this scenario simulates a product being relabeled mid-chain (e.g., changing origin)
    # we want to see if the blockchain catches it where the traditional log doesn't
    print("\n[SCENARIO] Product mislabeling")
    print("  (TODO: add origin event, then change origin detail in both systems)")


def scenario_labor_falsification(trad_log, blockchain, actors, product_id):
    # this scenario simulates removing or falsifying labor compliance records
    # this is one of the key ethical transparency failures mentioned in the proposal
    print("\n[SCENARIO] Labor compliance falsification")
    print("  (TODO: add compliance event, then delete or edit it in both systems)")


# =============================================================================
# SECTION 6 - MAIN ENTRY POINT
# This is where the program starts running. It sets up actors, initializes
# both systems, and runs the scenarios.
# =============================================================================

def main():
    print("=" * 60)
    print("  Blockchain vs Traditional Supply Chain Simulation")
    print("  Senior Thesis - Foundation Build")
    print("=" * 60)

    # --- Create the supply chain actors ---
    supplier = Supplier("GreenLeaf Farms", "Vietnam")          # create a supplier
    manufacturer = Manufacturer("TechWear Inc.", "Bangladesh")  # create a manufacturer
    distributor = Distributor("FastRoute Logistics", "USA")    # create a distributor

    # store all actors in a list so we can pass them to scenarios easily
    actors = [supplier, manufacturer, distributor]

    # --- Define a test product ---
    product_id = "PROD-001"   # this is the ID of the product we are tracking

    # --- Initialize both logging systems ---
    print("\nInitializing systems...")
    trad_log = TraditionalLog()  # create the traditional log
    blockchain = Blockchain()    # create the blockchain (also creates the genesis block)

    # --- Run a simple demo event to show both systems working ---
    print("\n--- Demo: Adding one event to each system ---")

    # create a product origin event (where the product starts)
    origin_event = SupplyChainEvent(
        event_type="origin",          # the type of event
        actor=supplier,               # the supplier is responsible for the origin
        product_id=product_id,        # which product
        details={                     # extra details about the origin
            "raw_material": "Cotton",
            "farm_certified": True,
            "labor_standard": "Fair Trade"
        }
    )

    trad_log.add_record(origin_event)   # log the event in the traditional system
    blockchain.add_block(origin_event)  # log the event in the blockchain system

    # show what is stored in each system right now
    trad_log.display_all()    # print the traditional log
    blockchain.display_all()  # print the blockchain

    # validate the blockchain (should be clean since we haven't touched anything)
    blockchain.is_chain_valid()

    # --- Print scenario stubs so we know what is coming ---
    print("\n--- Upcoming Scenarios (stubs) ---")
    scenario_normal_operation(trad_log, blockchain, actors, product_id)     # run normal scenario stub
    scenario_record_tampering(trad_log, blockchain, actors, product_id)     # run tamper scenario stub
    scenario_product_mislabeling(trad_log, blockchain, actors, product_id)  # run mislabel scenario stub
    scenario_labor_falsification(trad_log, blockchain, actors, product_id)  # run labor scenario stub

    print("\nFoundation complete. Ready to build out scenarios.")


# this is standard Python - only run main() if this file is run directly (not imported)
if __name__ == "__main__":
    main()
