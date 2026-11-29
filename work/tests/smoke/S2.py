"""Original-client key sequence for S2. Run directly or via run_all.sh."""
SCENARIO = {'keys': ['42', '-1', '-1', '-6', '-7', '-1', '-6', '-7'],
 'requests': ['o 1 1001', 'quest accept', 'o 1 1001', 'quest finish']}

if __name__ == '__main__':
    from smoke import main
    main(['S2'])
