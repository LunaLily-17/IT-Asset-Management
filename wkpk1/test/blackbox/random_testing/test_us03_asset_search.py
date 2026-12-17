import random
from wkpk1.test.discovery import A,B,C,ALL,MENU,Discovery,case


class RandomSearch(Discovery):
    @case("R-001",MENU,"seed 7095, 48 mixed queries","intersection of independently specified ID sets")
    def test_generated_filter_subsets(self):
        # Reference sets come from the fixture, independent of the search code.
        options={
            "asset_id":[(A,[A]),(C,[C])],
            "category":[("Hardware",[A,B]),("Software",[C])],
            "status":[("AVAILABLE",ALL),("Lost",[])],
            "location":[("orth",[A,C]),("Offi",[A,B])],
            "manufacturer":[("HP",[B]),("Dell",[A])],
            "model":[("LATITUDE",[A]),("pro",[B])],
            "search":[("N-10",[A]),("iNsT",[C]),("Office",[A,B])],
        }
        rng=random.Random(7095)
        for _ in range(48):
            params=dict(limit=rng.randint(1,3),offset=rng.randint(0,3))
            selected=set(ALL)
            for field in rng.sample(list(options),rng.randint(1,4)):
                params[field],keys=rng.choice(options[field])
                selected.intersection_update(keys)
            self.query(params,sorted(selected))

    @case("R-002",MENU,"seed 4, shuffled IDs and mixed-case terminal input","all records listed, known and unknown keys distinguished")
    def test_shuffled_detail_requests(self):
        rng=random.Random(4)
        pairs=[(A,"Atlas"),(B,"Birch"),(C,"Code"),("HW-MISSING",None),("X",None)]
        rng.shuffle(pairs)
        text=self.terminal("3")
        for key,title in pairs:
            self.assertEqual(key in text,title is not None)
            self.detail(key,title)
