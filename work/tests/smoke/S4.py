"""Original-client key sequence for S4. Run directly or via run_all.sh."""
SCENARIO = {'keys': ['51',
          '-6',
          '-6',
          'wait=2800',
          '-6',
          '-6',
          'wait=2400',
          '-6',
          '-6',
          'wait=2400',
          '-4',
          '-6',
          '-6',
          '-6',
          'wait=2400',
          '57',
          'wait=3800',
          '53',
          '-4'],
 'requests': ['battle', 'attack 3', 'peta 3', 'cast', 'skill 3', 'f9', '#4']}

if __name__ == '__main__':
    from smoke import main
    main(['S4'])
