import re
from wkpk1.test.discovery import A,B,C,ALL,DOCS,Discovery,queries


class Frames(Discovery):
    """Lab 8 search.txt frames in generator order."""


def scenarios():
    # Invalid selections use None for rejection. An empty inventory is a valid empty result.
    frames=re.split(r"Test Case\s+",(DOCS/"search.tsl").read_text())[1:]
    if len(frames)!=15:
        raise ValueError("Review updated TSL frames")
    for index,frame in enumerate(frames,1):
        fields=dict(re.findall(r"(\w+)\s*:\s*([^\n]+)",frame))
        category=fields.get("Category","Any")
        page=fields.get("Page","First")
        if category=="Invalid" or page=="Invalid":
            yield f"frame_{index}",3,({"category":"Other"} if category=="Invalid" else {"limit":0}),None
            continue
        size=0 if fields["Inventory"]=="Empty" else 3
        expected={"Any":ALL,"Hardware":[A,B],"Software":[C]}[category] if size else []
        params=dict(limit=1,offset=int(page=="Second"))
        if category!="Any":
            params["category"]=category
        if fields.get("Location")=="North":
            params["location"]="north"
            expected=[key for key in expected if key!=B]
        yield f"frame_{index}",size,params,expected


queries(Frames,"CP",scenarios())
