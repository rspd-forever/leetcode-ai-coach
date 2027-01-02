first try,10min; brute force. 就是先找总共unique的元素，然后从理论上最大的连续数从高往低试，在每个moving window测试substring是否unique，是就直接返回window size，否就继续，直到1
