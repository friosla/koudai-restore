"""Original-client key sequence for S5. Run directly or via run_all.sh."""
SCENARIO = {'keys': ['49',
          '-6',
          '-7',
          '51',
          '-6',
          '-7',
          '55',
          '-6',
          '-6',
          'text=星光',
          'command=确定',
          '57',
          '-6',
          '-6',
          '48',
          '-6',
          '-7',
          '-7',
          '-6'],
 'requests': ['detail 1',
              'detail 3',
              'detail 7',
              'input',
              'submit 星光',
              'detail 9',
              'count',
              'detail 0',
              'detail r']}

if __name__ == '__main__':
    from smoke import main
    main(['S5'])
