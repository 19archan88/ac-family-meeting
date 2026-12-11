"""Read-only routing for a family's stated stage; never infer a real meeting."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def plan(stage='unknown', task='prepare', storage='undecided', guidance='unknown',
         known_members=False, known_age=False, has_history=False):
    for value,allowed in [(stage,('first','ongoing','unknown')),(task,('prepare','analyze')),
                          (storage,('session','archive','undecided')),
                          (guidance,('unknown','offered','declined'))]:
        if value not in allowed:
            raise ValueError('Unsupported starter choice')
    # Actual meeting history is stronger evidence than a generic "first use" label.
    effective='ongoing' if has_history else stage
    resources=[]
    offer=guidance=='unknown' and (effective!='unknown' or task=='analyze')
    card='weekly-meeting' if task=='analyze' or effective=='ongoing' else 'first-meeting'
    if offer:
        for slug in (card,'family-handbook'):
            assets=ROOT/'assets/toolkit'
            index=json.loads((assets/'index.json').read_text(encoding='utf-8'))
            if index['content_sha256']!=hashlib.sha256((assets/'content.json').read_bytes()).hexdigest():
                raise ValueError('Bundled print content changed; rebuild and verify resources')
            entry=index['items'][slug]
            paths={}
            for label,suffix in (('pdf','pdf'),('word','docx'),('html','html'),('markdown','md')):
                path=assets/(slug+'.'+suffix)
                if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=entry['files'][suffix]:
                    raise ValueError('Bundled family resource missing or unverified: '+slug+'.'+suffix)
                paths[label]=str(path.resolve())
            resources.append({'id':slug,'default_formats':['pdf','word'],'optional_formats':['html','markdown'],**paths})
    questions=[]
    if task=='prepare':
        if effective=='unknown':
            questions.append('你们准备第一次开，还是已经开过、想调整做法？')
        elif not known_members or not known_age:
            fields=[]
            if not known_members:fields.append('这次大概有哪些人参加')
            if not known_age:fields.append('孩子大约多大')
            questions.append('？'.join(['；'.join(fields),'']))
    return {'stage':effective,'task':task,'storage':storage,
            'priority':'analyze_material_first' if task=='analyze' else 'help_family_prepare',
            'offer_timing':'after_analysis' if task=='analyze' else 'now' if offer else 'not_now',
            'resources':resources,'questions':questions,
            'check_only_if_unclear':['actual_date','actual_participants','source_attribution','visible_history'] if task=='analyze' else [],
            'defer_until_needed':['birth_date','school_rules','semester_calendar','reminder_months'],
            'profile_required_for_guidance':False,'family_state_writes':False,
            'notice':'只根据已知情境选资料；不证明会议已发生、指南已读或用户已同意保存。'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=('first','ongoing','unknown'),default='unknown')
    parser.add_argument('--task',choices=('prepare','analyze'),default='prepare')
    parser.add_argument('--storage',choices=('session','archive','undecided'),default='undecided')
    parser.add_argument('--guidance',choices=('unknown','offered','declined'),default='unknown')
    parser.add_argument('--known-members',action='store_true')
    parser.add_argument('--known-age',action='store_true')
    parser.add_argument('--has-history',action='store_true')
    args=parser.parse_args()
    print(json.dumps(plan(args.stage,args.task,args.storage,args.guidance,args.known_members,args.known_age,args.has_history),ensure_ascii=False,indent=2))


if __name__=='__main__':
    from cli_support import run_cli
    run_cli(main)
