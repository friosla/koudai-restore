"""Original-client key sequence for S3. Run directly or via run_all.sh."""
SCENARIO = {'keys': ['49', '-6', '-6', 'wait=500', 'wait=750', 'wait=900', 'wait=1200', 'wait=3000'],
 'requests': ['detail 1', 'story', 'storyend patrol']}

if __name__ == '__main__':
    from smoke import main
    main(['S3'])
