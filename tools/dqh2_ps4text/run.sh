python3 -I -c "import sys,runpy; sys.path.insert(0,'/tmp/w/db'); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')" "$@"
