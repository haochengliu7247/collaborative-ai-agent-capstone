"""Launch the offline, loopback-only browser application with Waitress."""
import argparse
import logging
from pathlib import Path
from waitress import serve
from webapp.app import create_app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=5055)
    args = parser.parse_args()
    log_directory = Path(__file__).resolve().parent / '.runtime'
    log_directory.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',
                        handlers=[logging.FileHandler(log_directory/'server.log',encoding='utf-8')])
    app = create_app()
    app.extensions['tms_repository'].initialize_catalogs()
    logging.info('SQL Server connected; modeled catalogs ready. Open http://127.0.0.1:%s',args.port)
    serve(app,host='127.0.0.1',port=args.port,threads=4)


if __name__ == '__main__': main()
