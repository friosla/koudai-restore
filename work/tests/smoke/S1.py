"""Original-client key sequence for S1. Run directly or via run_all.sh."""
SCENARIO = {'keys': ['-3', '-3', '-4', '-4', '-4', '-4', 'wait=1200', '-4', '-4', 'wait=1200'],
 'requests': ['t l 2001', 't l 2002'],
 'movement': ['#3', '#4', '#4', '#4', 't l 2001', '#4', 't l 2002']}

if __name__ == '__main__':
    from smoke import main
    main(['S1'])
