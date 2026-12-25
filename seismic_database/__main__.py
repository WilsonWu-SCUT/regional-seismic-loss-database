import argparse
import json
from .reader import Database, DataError, DataUnavailableError


def main():
    parser = argparse.ArgumentParser(description='Read and validate the seismic database')
    parser.add_argument('command', choices=('inspect','validate'))
    parser.add_argument('directory', nargs='?', default='data')
    parser.add_argument('--release', action='store_true', help='Require all final data tables')
    args = parser.parse_args()
    try:
        db = Database(args.directory)
        if args.command == 'inspect':
            result = {'status':db.manifest['status'],'models':len(db.models()),
                      'residential':len(db.models(occupancy='residential')),
                      'office':len(db.models(occupancy='office')),'tables':db.manifest['tables']}
        else:
            result = db.validate(release=args.release)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get('ok',True) else 1
    except (DataError,DataUnavailableError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)},ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
