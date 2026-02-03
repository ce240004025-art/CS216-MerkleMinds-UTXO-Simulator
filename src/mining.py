# src/mining.py

import time


def mine_block(miner_address, mempool, utxo_manager, num_txs=5):
    """
    Simulate mining a block:
    1. Pick top transactions from mempool
    2. Update UTXO set
    3. Reward miner with total fees
    4. Remove mined transactions from mempool
    """

    # 1. Get transactions from mempool
    transactions = mempool.get_top_transactions(num_txs)

    if not transactions:
        print("No transactions to mine.")
        return False

    print(f"Mining block with {len(transactions)} transactions...")

    total_fees = 0.0

    # 2. Process each transaction
    for tx in transactions:
        input_sum = 0.0
        output_sum = 0.0

        # Remove input UTXOs
        for inp in tx.inputs:
            prev_tx = inp["prev_tx"]
            index = inp["index"]
            amount = inp.get("amount", 0)

            removed = utxo_manager.remove_utxo(prev_tx, index)
            if not removed:
                print(f"Error removing UTXO ({prev_tx}, {index})")
                return False

            input_sum += float(amount)

        # Add output UTXOs
        for idx, out in enumerate(tx.outputs):
            amount = out["amount"]
            address = out["address"]

            added = utxo_manager.add_utxo(
                tx.tx_id,
                idx,
                amount,
                address
            )

            if not added:
                print("Error adding output UTXO")
                return False

            output_sum += float(amount)

        fee = input_sum - output_sum
        total_fees += fee

    # 3. Miner reward (coinbase transaction)
    coinbase_tx_id = f"coinbase_{int(time.time())}"
    utxo_manager.add_utxo(
        coinbase_tx_id,
        0,
        total_fees,
        miner_address
    )

    print(f"Miner '{miner_address}' rewarded with {total_fees} BTC")

    # 4. Remove transactions from mem
