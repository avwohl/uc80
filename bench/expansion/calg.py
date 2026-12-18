"""Whole modules and observable calls into C Algorithms."""


def cases(files):
    cases = {
        "arraylist": (
            "ArrayList *a = arraylist_new(2);",
            "arraylist_append(a,v+i);",
            "arraylist_sort(a,cmp);",
            "a->data[i]",
        ),
        "avl-tree": (
            "AVLTree *a = avl_tree_new(cmp);",
            "avl_tree_insert(a,v+i,v+((i+1)%8));",
            "",
            "avl_tree_lookup(a,v+7-i)",
        ),
        "rb-tree": (
            "RBTree *a = rb_tree_new(cmp);",
            "rb_tree_insert(a,v+i,v+((i+2)%8));",
            "",
            "rb_tree_lookup(a,v+7-i)",
        ),
        "binary-heap": (
            "BinaryHeap *a = binary_heap_new(BINARY_HEAP_TYPE_MIN,cmp);",
            "binary_heap_insert(a,v+i);",
            "",
            "binary_heap_pop(a)",
        ),
        "binomial-heap": (
            "BinomialHeap *a = binomial_heap_new(BINOMIAL_HEAP_TYPE_MAX,cmp);",
            "binomial_heap_insert(a,v+i);",
            "",
            "binomial_heap_pop(a)",
        ),
        "list": (
            "ListEntry *a = NULL;",
            "list_append(&a,v+i);",
            "list_sort(&a,cmp);",
            "list_nth_data(a,i)",
        ),
        "slist": (
            "SListEntry *a = NULL;",
            "slist_append(&a,v+i);",
            "slist_sort(&a,cmp);",
            "slist_nth_data(a,i)",
        ),
        "queue": (
            "Queue *a = queue_new();",
            "if(i%2)queue_push_head(a,v+i);else queue_push_tail(a,v+i);",
            "",
            "queue_pop_head(a)",
        ),
        "sortedarray": (
            "SortedArray *a = sortedarray_new(2,cmp);",
            "sortedarray_insert(a,v+i);",
            "",
            "sortedarray_get(a,i)",
        ),
        "trie": (
            'char *keys[]={"bus","bust","on","one","only","able","busk","apple"}; Trie *a=trie_new();',
            "trie_insert(a,keys[i],v+i);",
            "",
            "trie_lookup(a,keys[7-i])",
        ),
        "hash-table": (
            "HashTable *a=hash_table_new(hf,eq);",
            "hash_table_insert(a,v+i,v+((i+3)%8));",
            "",
            "hash_table_lookup(a,v+i)",
        ),
        "bloom-filter": (
            "BloomFilter *a = bloom_filter_new(128,hf,3);",
            "if(i%2)bloom_filter_insert(a,v+i);",
            "",
            "bloom_filter_query(a,v+7-i)",
        ),
        "set": ("Set *a = set_new(hf,eq);", "if(i%3)set_insert(a,v+i);", "", "set_query(a,v+7-i)"),
    }
    for name, (init, act, more, read) in cases.items():
        code = (
            files["src/" + name + ".h"]
            + "\n"
            + files["src/" + name + ".c"].replace('#include "' + name + '.h"', "")
            + "\n#include <stdio.h>\n"
        )
        if "cmp" in init + more:
            code += "static int cmp(void *x,void *y){return *(int*)x-*(int*)y;}\n"
        if "eq" in init:
            code += "static int eq(void *x,void *y){return *(int*)x==*(int*)y;}\n"
        if "hf" in init:
            code += "static unsigned hf(void *x){return (unsigned)*(int*)x;}\n"
        if name not in {"set", "bloom-filter"}:
            read = "*(int*)" + read
        code += f"""int main(void){{
    int v[]={{8,1,6,4,2,7,5,3}}, i;
    {init}
    for(i=0;i<8;i++){{ {act} }}
    {more}
    for(i=0;i<8;i++) putchar('0'+{read});
    putchar('\\n');
    {name.replace("-", "_")}_free(a);
    return 0;
}}
"""
        yield (name, "src/" + name + ".c", code)
