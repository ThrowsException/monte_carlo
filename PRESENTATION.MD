Basic Commission Calculation

100 Deals ranging from 500k to 3M for a year

100 commissions ranging from 5-10% (decimal so 5.12% is valid, not just whole percents)

Contrived 
Calculating in Python is pretty easy

```python
# Example
payouts = [value*rate for value,rate in deals]
```

Pretty simple


C Example
Cheating a little bit ill just export to a CSV and read it from C and copy out the "commission" engine

Timing each of these 

| Approach | Time |
|---|---|
| Python| 0.0001 seconds |
| Postgres| 0.0004 seconds |
| C| 0.000000531 seconds |

So C is about 1000x faster but at this scale who cares? 


Lets do it 10k Times (Monte Carlo)

Well drop postgres for now focus on C vs Python

We're going to assume all deals are in negotiation and have a 75% win rate. well calcuate the total payouts and total deals

| Approach | Time |
|---|---|
| Python| 0.401 seconds |
| C| 0.006901269 seconds |

Ok were about 75% faster

How about 10M

| Approach | Time |
|---|---|
| Python| 400 seconds |
| C| 6.5 seconds |

66% faster. OK difference is pretty clear but so what. compiled small langugae beats general purpose interpreted language. well duh


We can make python faster and close the gap. numpy to the rescue

Gap is actually in pythons favor now. around 4s for this iteration

even an optimized python version is about on par with C.


More extreme solutions Numba 
Compiles the work to machine code and uses all cores. this could take times down to 0.1s


Other solutions done by claude. 
- vanilla multi process python comes in about 3s



CUDA Implementation
Cuda is 1000's of threads all working on the same data

Claude helped me write this because im still learning how/when to free things with cudamalloc/cudafree. Ive never done in depth memory allocation by hand before

Take aways
- Loops kill perf
- Do things up front if you can (calculations)
- Avoid expensive conversions (Decimal(), Number(), str())
