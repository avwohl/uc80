"""Small deterministic callers for independent routines in TheAlgorithms/C."""

from . import INT_CHECK

HEADER = """
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
#include <limits.h>
#include <ctype.h>
typedef unsigned int uint;
struct ListNode { int val; struct ListNode *next; };
struct TreeNode { int val; struct TreeNode *left, *right; };
"""

# Each entry is an upstream file number, followed by the call to exercise.
# Mutable arrays are separate objects so mutations are checked on return.
SCALARS = {
    3: 'lengthOfLongestSubstring("qrqtstuabcdiefghikipqpq")',
    4: 'findMedianSortedArrays(a,n,b,6)*2',
    7: 'reverse(12031)', 8: 'myAtoi("   -18924x")', 9: 'isPalindrome(12321)',
    10: 'isMatch("abaacaaad","ab.*ca*d")', 11: 'maxArea(a,n)',
    13: 'romanToInt("MCMXCIV")', 16: 'threeSumClosest(a,n,19)',
    20: 'isValid("{{([[]]{})[{}]}}")', 28: 'strStr("bbabacaaababacabac","ababac")',
    29: 'divide(20473,23)', 32: 'longestValidParentheses(")()(()))()()(())(")',
    35: 'searchInsert(a,n,12)', 42: 'trap(a,n)', 45: 'jump(a,n)',
    50: 'myPow(1.25,12)*128', 53: 'maxSubArray(a,n)', 62: 'uniquePaths(8,7)',
    63: 'uniquePathsWithObstacles(rows,3,cols)', 69: 'mySqrt(31259)',
    79: 'exist(board,3,cols,"ABEDG")', 98: 'isValidBST(root)',
    101: 'isSymmetric(root)', 104: 'maxDepth(root)', 110: 'isBalanced(root)',
    112: 'hasPathSum(root,13)', 121: 'maxProfit(a,n)', 124: 'maxPathSum(root)',
    125: 'isPalindrome("A man, a plan, a canal: Panama")', 136: 'singleNumber(a,n)',
    141: 'hasCycle(head)', 153: 'findMin(a,n)',
    160: 'getIntersectionNode(head,head->next->next)->val', 169: 'majorityElement(a,n)',
    190: 'reverseBits(0x21436587UL)', 191: 'hammingWeight(0x47daeb11UL)',
    201: 'rangeBitwiseAnd(859,885)', 215: 'findKthLargest(a,n,5)',
    217: 'containsDuplicate(a,n)', 223: 'computeArea(-5,2,5,7,-2,3,7,9)',
    230: 'kthSmallest(root,4)', 231: 'isPowerOfTwo(16384)', 234: 'isPalindrome(head)',
    236: 'lowestCommonAncestor(root,root->left->left,root->left->right)->val',
    242: 'isAnagram("assassination","nationassassi")', 268: 'missingNumber(a,n)',
    274: 'hIndex(a,n)', 278: 'firstBadVersion(16000)', 287: 'findDuplicate(a,n)',
    367: 'isPerfectSquare(12769)', 387: 'firstUniqChar("abcabcxyzzy")',
    389: 'findTheDifference("abcddba","adcbabed")', 404: 'sumOfLeftLeaves(root)',
    434: 'countSegments("   this  sentence has   six words here  ")',
    461: 'hammingDistance(3251,13910)', 476: 'findComplement(743)',
    485: 'findMaxConsecutiveOnes(a,n)', 509: 'fib(12)',
    520: 'detectCapitalUse("Repetition")', 540: 'singleNonDuplicate(a,n)',
    561: 'arrayPairSum(a,n)', 567: 'checkInclusion("abracadabra","bbadbracaabraqq")',
    647: 'countSubstrings("aaaaabbaacaaa")', 674: 'findLengthOfLCIS(a,n)',
    700: 'searchBST(root,6)->val', 704: 'search(a,n,17)',
    771: 'numJewelsInStones("aBC","abBbBabaaxXXaCBB")',
    807: 'maxIncreaseKeepingSkyline(rows,3,cols)', 852: 'peakIndexInMountainArray(a,n)',
    876: 'middleNode(head)->val', 931: 'minFallingPathSum(rows,3,cols)',
    938: 'rangeSumBST(root,3,8)',
    953: 'isAlienSorted(words,4,"abcdefghijklmnopqrstuvwxyz")',
    965: 'isUnivalTree(root)', 979: 'distributeCoins(root)', 997: 'findJudge(4,rows,3,cols)',
    1026: 'maxAncestorDiff(root)', 1137: 'tribonacci(13)',
    1147: 'longestDecomposition("ghiabcdefhelloadamhelloabcdefghi")',
    1184: 'distanceBetweenBusStops(a,n,1,7)',
    1189: 'maxNumberOfBalloons("bloooanlonlbolanballoon")',
    1207: 'uniqueOccurrences(a,n)', 1283: 'smallestDivisor(a,n,21)',
    1524: 'numOfSubarrays(a,n)', 1653: 'minimumDeletions("aababbabaabaabb")',
    1657: 'closeStrings("aabbcccd","abcdcdab")', 1695: 'maximumUniqueSubarray(a,n)',
    1704: 'halvesAreAlike("northwestern")', 1752: 'check(a,n)',
    1833: 'maxIceCream(a,n,34)', 1838: 'maxFrequency(a,n,11)',
    2024: 'maxConsecutiveAnswers("TTFFTFFTFTTTTFTF",3)',
    2125: 'numberOfBeams(bank,4)', 2130: 'pairSum(head)',
    2222: 'numberOfWays("110011010010100111")', 2256: 'minimumAverageDifference(a,n)',
    2270: 'waysToSplitArray(a,n)', 2279: 'maximumBags(a,6,b,6,12)',
}

# Additional output forms for string, array, list and tree producers.
OTHERS = {
    1: 'out=twoSum(a,n,21,&len);', 2: 'walk(addTwoNumbers(head,second));',
    12: 'puts(intToRoman(1984));',
    17: 'char **p=letterCombinations("27",&len); for(int i=0;i<len;i++) puts(p[i]);',
    21: 'walk(mergeTwoLists(head,second));', 24: 'walk(swapPairs(head));',
    26: 'len=removeDuplicates(a,n); out=a;', 27: 'len=removeElement(a,n,3); out=a;',
    38: 'puts(countAndSay(7));', 66: 'out=plusOne(a,n,&len);', 75: 'sortColors(a,n);len=n;out=a;',
    82: 'walk(deleteDuplicates(head));', 83: 'walk(deleteDuplicates(head));',
    94: 'out=inorderTraversal(root,&len);', 108: 'tree(sortedArrayToBST(a,n));',
    109: 'tree(sortedListToBST(head));', 119: 'out=getRow(10,&len);',
    142: 'tail->next=head->next; show_word(detectCycle(head)->val);',
    189: 'rotate(a,n,5);len=n;out=a;', 203: 'walk(removeElements(head,3));',
    206: 'walk(reverseList(head));', 226: 'tree(invertTree(root));',
    283: 'moveZeroes(a,n);len=n;out=a;', 344: 'reverseString(s,strlen(s));puts(s);',
    442: 'out=findDuplicates(a,n,&len);', 617: 'tree(mergeTrees(root,other));',
    669: 'tree(trimBST(root,3,8));', 701: 'tree(insertIntoBST(root,5));',
    709: 'puts(toLowerCase(s));', 905: 'out=sortArrayByParity(a,n,&len);',
    917: 'puts(reverseOnlyLetters(s));', 977: 'out=sortedSquares(a,n,&len);',
    1008: 'tree(bstFromPreorder(a,n));', 1019: 'out=nextLargerNodes(head,&len);',
    1089: 'duplicateZeros(a,n);len=n;out=a;', 1769: 'out=minOperations("0010101100",&len);',
    2095: 'walk(deleteMiddle(head));',
}

SORTED = "1,2,3,5,7,9,10,11,14,16,17,19"
MIXED = "3,1,4,1,5,9,2,6,5,3,5,8,9,7"
DATA = {
    26: "1,1,2,3,3,3,4,5,5,7,9", 42: "0,1,0,2,1,0,1,3,2,1,2,1",
    53: "-3,2,-1,8,-4,6,3,-4,7,-12", 66: "8,7,6,5,9,9,9",
    75: "2,0,1,2,0,2,1,1,0,2,1", 136: "1,2,3,5,6,4,2,6,3,1,5",
    153: "9,11,13,19,2,4,5,7", 169: "5,3,5,5,1,5,4,5,5",
    268: "4,1,8,9,3,7,2,0,5", 283: "0,1,0,0,2,3,0,4,0,5",
    287: "2,1,7,4,3,5,3,6", 442: "4,3,2,7,8,2,3,1",
    485: "0,1,1,1,0,0,1,0,1,1,1,1,0", 540: "1,1,2,2,3,4,4,6,6,7,7",
    852: "1,2,3,4,7,8,10,9,3,2,1", 977: "-7,-5,-2,-1,0,2,4,9",
    1008: "8,4,2,6,10,9,12", 1089: "1,0,2,3,0,4,5,0",
    1752: "4,5,5,7,9,1,1,3", 2279: "5,7,10,13,17,20",
}

TREE = """
static void tree(struct TreeNode *p) {
    if(!p) { putchar('.'); return; }
    show_word(p->val); tree(p->left); tree(p->right);
}
"""
LIST = """
static void walk(struct ListNode *p) {
    while(p) { show_word(p->val); p=p->next; }
}
static struct ListNode *make_node(int x, struct ListNode *next) {
    struct ListNode *p=malloc(sizeof *p); p->val=x; p->next=next; return p;
}
"""


def driver(i, expr):
    before = ""
    decl = []
    if "head" in expr:
        before += LIST
        vals = [1, 3, 3, 6, 6, 8] if i != 234 else [1, 3, 5, 5, 3, 1]
        decl.append(f"struct ListNode *tail=make_node({vals[-1]},0), *head=tail;")
        decl.extend(f"head=make_node({x},head);" for x in vals[-2::-1])
        if "second" in expr:
            decl.append("struct ListNode *second=make_node(2,make_node(5,make_node(7,0)));")
    if "tree(" in expr and "root" not in expr:
        before += TREE
    if "root" in expr:
        before += TREE
        decl.append("""struct TreeNode nodes[7]={
            {8,0,0},{4,0,0},{10,0,0},{2,0,0},{6,0,0},{9,0,0},{12,0,0}};
            struct TreeNode *root=nodes;
            for(int i=0;i<3;i++){ nodes[i].left=nodes+2*i+1; nodes[i].right=nodes+2*i+2; }""")
        if i == 617:
            decl.append("struct TreeNode *other=malloc(sizeof *other); *other=nodes[2];")
        if i == 979:
            decl.append("for(int i=0;i<7;i++) nodes[i].val=i?0:7;")
    if "a,n" in expr or "a,6" in expr:
        data = DATA.get(i, SORTED if i in (4,35,108,704) else MIXED)
        decl.append(f"int a[]={{{data}}},n=sizeof a/sizeof a[0];")
    if i in (4,2279):
        decl.append("int b[]={1,3,5,6,10,13};")
    if i in (63,807,931,997):
        grid = {63: "{{0,0,0},{0,1,0},{0,0,0}}",
                997: "{{1,4},{2,4},{3,4}}"}.get(i, "{{1,7,6},{5,4,3},{2,9,8}}")
        dim = 2 if i == 997 else 3
        decl.append(f"int g[3][3]={grid}, *rows[]={{g[0],g[1],g[2]}},cols[]={{{dim},{dim},{dim}}};")
    if i == 79:
        decl.append('char *board[]={"ABC","DEF","GHI"}; int cols[]={3,3,3};')
    if i == 953:
        decl.append('char *words[]={"alien","all","apple","zero"};')
    if i == 2125:
        decl.append('char *bank[]={"011001","000000","010100","001000"};')
    if i in (344,709,917):
        decl.append('char s[]="Test-ab-racecar-XY1";')
    if i == 278:
        before += "bool isBadVersion(int v){return v>=11171;}\n"
    if "len" in expr and i in OTHERS and i != 344:
        decl.append("int len=0,*out=0;")
        if i != 17:
            expr += 'for(int i=0;i<len;i++)show_word(out[i]);'
    return (before + "int main(void){\n" + "\n".join(decl) + "\n" + expr +
            '\nputs(""); return 0;}\n')


def cases(files):
    for i in sorted(SCALARS.keys() | OTHERS.keys()):
        path = f"leetcode/src/{i}.c"
        body = files[path]
        # Some files present alternatives defining the same function.
        stop = {3: 35, 21: 51, 28: 45, 35: 15, 520: 21, 704: 21, 977: 21}.get(i)
        if stop:
            body = "\n".join(body.splitlines()[:stop])
        if i == 32:
            body = "int getEndValidIndex(int*,char*,int,int);\n" + body
        if i == 124:
            body = body.replace("= -2147483648", "= INT_MIN;")
        if i == 215:
            body = body.replace("int *cmpval", "int cmpval")
        if i == 485:
            body = body.replace("int max(a,b)", "int max(int a,int b)")
        if i == 647:
            body = "int countPalin(char*,int,int,int);\n" + body
        if i == 1147:
            body = "int longestDecompositionDp(char*,int,int,int*);\n" + body
        if i == 1184:
            body = body.replace("auto i =", "int i =")
        if i == 1657:
            body = body.replace("const charLength", "const int charLength")
        call = OTHERS[i] if i in OTHERS else f'show_int((uint32_t)(long)({SCALARS[i]}));'
        if i == 190:
            call = f'show_int({SCALARS[i]});'
        yield str(i), path, HEADER + body + "\n" + INT_CHECK + driver(i, call)
