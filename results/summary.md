# Stage 0 benchmark results

One row per run and suite. Scores are automatic; `manual_avg_1_to_5` is filled from each run's manual_scores.csv.

| run_id | model | tag | context | suite | score_pct | passed | total | manual_avg_1_to_5 | median_ttft_s | median_gen_tps | peak_vram_mb | min_ram_available_mb | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261016-203150_qwen3.5-9b | Qwen3.5 9B |  | 8192 | tools | 93.3 | 28 | 30 |  | 2.383 | 51.903 | 7175 | 2543 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 7/8, recovery 3/4 |
| 20261016-203150_qwen3.5-9b | Qwen3.5 9B |  | 8192 | code | 80.0 | 8 | 10 |  | 2.816 | 51.431 | 7175 | 432 | 7 passed on the first try (2 attempts allowed); 2 replies cut off by max_tokens |
| 20261016-203150_qwen3.5-9b | Qwen3.5 9B |  | 8192 | research | 80.0 | 4 | 5 |  | 2.503 | 51.165 | 7137 | 920 | fact recall 0.8, citation accuracy 0.8 (automatic part); 1 replies cut off by max_tokens |
| 20261016-203150_qwen3.5-9b | Qwen3.5 9B |  | 8192 | vision | 100.0 | 5 | 5 |  | 2.857 | 51.48 | 7137 | 1595 |  |
| 20261016-203150_qwen3.5-9b | Qwen3.5 9B |  | 8192 | speed |  | 3 | 3 |  | 2.441 | 51.371 | 7137 | 444 | generation 51.371 tok/s; long input first token 3.603 s |
| 20261016-203150_qwen3.5-9b | Qwen3.5 9B |  | 8192 | headroom |  | 0 | 1 |  | 2.395 | 51.986 | 7137 | 1653 | only 1660 MB of RAM available; Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261016-211030_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | tools | 86.7 | 26 | 30 |  | 2.88 | 41.443 | 9297 | 299 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 6/8, recovery 2/4 |
| 20261016-211030_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | code | 40.0 | 4 | 10 |  | 3.216 | 35.649 | 9306 | 2702 | 4 passed on the first try (2 attempts allowed); 12 replies cut off by max_tokens |
| 20261016-211030_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | research | 100.0 | 5 | 5 |  | 2.763 | 39.215 | 9306 | 3366 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261016-211030_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | vision | 100.0 | 5 | 5 |  | 2.753 | 41.041 | 9306 | 3870 |  |
| 20261016-211030_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | speed |  | 3 | 3 |  | 2.569 | 39.803 | 9306 | 2945 | generation 39.803 tok/s; long input first token 4.922 s |
| 20261016-211030_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | headroom |  | 0 | 1 |  | 2.506 | 44.486 | 9306 | 4346 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-102529_qwen3.5-9b | Qwen3.5 9B |  | 8192 | tools | 100.0 | 30 | 30 |  | 0.221 | 54.183 | 7160 | 1167 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261024-102529_qwen3.5-9b | Qwen3.5 9B |  | 8192 | code | 90.0 | 9 | 10 |  | 0.564 | 53.735 | 7160 | 377 | 9 passed on the first try (2 attempts allowed) |
| 20261024-102529_qwen3.5-9b | Qwen3.5 9B |  | 8192 | research | 100.0 | 5 | 5 | 4.8 | 0.451 | 53.327 | 7118 | 302 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261024-102529_qwen3.5-9b | Qwen3.5 9B |  | 8192 | vision | 100.0 | 5 | 5 | 4.8 | 0.681 | 53.996 | 7118 | 650 |  |
| 20261024-102529_qwen3.5-9b | Qwen3.5 9B |  | 8192 | speed |  | 3 | 3 |  | 0.305 | 53.678 | 7118 | 270 | generation 53.678 tok/s; long input first token 1.56 s |
| 20261024-102529_qwen3.5-9b | Qwen3.5 9B |  | 8192 | headroom |  | 0 | 1 |  | 0.187 | 54.174 | 7118 | 667 | only 722 MB of RAM available; Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-105201_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | tools | 90.0 | 27 | 30 |  | 0.784 | 41.014 | 9295 | 428 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 7/8, recovery 2/4 |
| 20261024-105201_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | code | 80.0 | 8 | 10 |  | 1.092 | 36.486 | 9289 | 2748 | 7 passed on the first try (2 attempts allowed); 5 replies cut off by max_tokens |
| 20261024-105201_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | research | 100.0 | 5 | 5 | 5.0 | 0.731 | 38.791 | 9287 | 2010 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261024-105201_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | vision | 100.0 | 5 | 5 | 4.8 | 0.578 | 40.793 | 9287 | 3059 |  |
| 20261024-105201_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | speed |  | 3 | 3 |  | 0.582 | 39.761 | 9287 | 2054 | generation 39.761 tok/s; long input first token 2.912 s |
| 20261024-105201_gemma-4-12b-qat | Gemma 4 12B QAT |  | 8192 | headroom |  | 0 | 1 |  | 0.378 | 46.226 | 9287 | 3599 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-174523_qwen3.5-9b-q6 | Qwen3.5 9B Q6_K |  | 8192 | tools | 80.0 | 24 | 30 |  | 0.235 | 42.761 | 8500 | 532 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 5/8, recovery 1/4 |
| 20261024-174523_qwen3.5-9b-q6 | Qwen3.5 9B Q6_K |  | 8192 | code | 90.0 | 9 | 10 |  | 0.686 | 42.443 | 8472 | 458 | 7 passed on the first try (2 attempts allowed); 1 replies cut off by max_tokens |
| 20261024-174523_qwen3.5-9b-q6 | Qwen3.5 9B Q6_K |  | 8192 | research | 98.0 | 5 | 5 |  | 0.383 | 42.212 | 8506 | 1029 | fact recall 0.96, citation accuracy 1.0 (automatic part) |
| 20261024-174523_qwen3.5-9b-q6 | Qwen3.5 9B Q6_K |  | 8192 | vision | 100.0 | 5 | 5 |  | 0.705 | 42.615 | 8473 | 1016 |  |
| 20261024-174523_qwen3.5-9b-q6 | Qwen3.5 9B Q6_K |  | 8192 | speed |  | 3 | 3 |  | 0.283 | 42.412 | 8472 | 399 | generation 42.412 tok/s; long input first token 1.569 s |
| 20261024-174523_qwen3.5-9b-q6 | Qwen3.5 9B Q6_K |  | 8192 | headroom |  | 0 | 1 |  | 0.187 | 42.865 | 8473 | 1062 | only 1191 MB of RAM available; Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-181403_granite-4.2-8b | Granite 4.2 8B |  | 8192 | tools | 96.7 | 29 | 30 |  | 0.096 | 54.102 | 6823 | 1404 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 3/4 |
| 20261024-181403_granite-4.2-8b | Granite 4.2 8B |  | 8192 | code | 70.0 | 7 | 10 |  | 0.946 | 50.839 | 6824 | 521 | 6 passed on the first try (2 attempts allowed); 7 replies cut off by max_tokens |
| 20261024-181403_granite-4.2-8b | Granite 4.2 8B |  | 8192 | research | 97.5 | 5 | 5 |  | 0.56 | 53.391 | 6791 | 1204 | fact recall 0.95, citation accuracy 1.0 (automatic part) |
| 20261024-181403_granite-4.2-8b | Granite 4.2 8B |  | 8192 | vision |  | 0 | 0 |  |  |  |  |  | skipped: model is not marked vision = true in bench.toml |
| 20261024-181403_granite-4.2-8b | Granite 4.2 8B |  | 8192 | speed |  | 3 | 3 |  | 0.154 | 55.159 | 6791 | 1285 | generation 55.159 tok/s; long input first token 1.643 s |
| 20261024-181403_granite-4.2-8b | Granite 4.2 8B |  | 8192 | headroom |  | 0 | 1 |  | 0.174 | 57.333 | 6791 | 1823 | only 1808 MB of RAM available; Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-185125_gemma-4-e4b-qat | Gemma 4 E4B QAT |  | 8192 | tools | 96.7 | 29 | 30 |  | 0.135 | 72.87 | 4827 | 4984 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 3/4 |
| 20261024-185125_gemma-4-e4b-qat | Gemma 4 E4B QAT |  | 8192 | code | 100.0 | 10 | 10 |  | 0.315 | 72.05 | 4787 | 4159 | 9 passed on the first try (2 attempts allowed); 1 replies cut off by max_tokens |
| 20261024-185125_gemma-4-e4b-qat | Gemma 4 E4B QAT |  | 8192 | research | 97.5 | 5 | 5 |  | 0.229 | 73.611 | 4787 | 3783 | fact recall 1.0, citation accuracy 0.95 (automatic part) |
| 20261024-185125_gemma-4-e4b-qat | Gemma 4 E4B QAT |  | 8192 | vision | 100.0 | 5 | 5 |  | 0.266 | 81.078 | 4787 | 3672 |  |
| 20261024-185125_gemma-4-e4b-qat | Gemma 4 E4B QAT |  | 8192 | speed |  | 3 | 3 |  | 0.168 | 74.295 | 4787 | 3884 | generation 74.295 tok/s; long input first token 1.066 s |
| 20261024-185125_gemma-4-e4b-qat | Gemma 4 E4B QAT |  | 8192 | headroom |  | 0 | 1 |  | 0.117 | 87.281 | 4787 | 3684 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-203814_qwen3.5-9b_seed7 | Qwen3.5 9B | seed7 | 8192 | tools | 100.0 | 30 | 30 |  | 0.225 | 54.049 | 7110 | 5498 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261024-203814_qwen3.5-9b_seed7 | Qwen3.5 9B | seed7 | 8192 | code | 90.0 | 9 | 10 |  | 0.539 | 53.627 | 7116 | 3037 | 9 passed on the first try (2 attempts allowed) |
| 20261024-203814_qwen3.5-9b_seed7 | Qwen3.5 9B | seed7 | 8192 | research | 80.0 | 4 | 5 |  | 0.465 | 53.287 | 7098 | 1314 | fact recall 0.8, citation accuracy 0.8 (automatic part); 1 replies cut off by max_tokens |
| 20261024-203814_qwen3.5-9b_seed7 | Qwen3.5 9B | seed7 | 8192 | vision | 100.0 | 5 | 5 |  | 0.689 | 53.817 | 7132 | 518 |  |
| 20261024-203814_qwen3.5-9b_seed7 | Qwen3.5 9B | seed7 | 8192 | speed |  | 3 | 3 |  | 0.249 | 53.677 | 7115 | 2129 | generation 53.677 tok/s; long input first token 1.471 s |
| 20261024-203814_qwen3.5-9b_seed7 | Qwen3.5 9B | seed7 | 8192 | headroom |  | 0 | 1 |  | 0.176 | 54.379 | 7075 | 548 | only 546 MB of RAM available; Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-205639_gemma-4-e4b-qat_seed7 | Gemma 4 E4B QAT | seed7 | 8192 | tools | 90.0 | 27 | 30 |  | 0.147 | 72.817 | 4795 | 5873 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 1/4 |
| 20261024-205639_gemma-4-e4b-qat_seed7 | Gemma 4 E4B QAT | seed7 | 8192 | code | 100.0 | 10 | 10 |  | 0.346 | 72.125 | 4786 | 5361 | 10 passed on the first try (2 attempts allowed) |
| 20261024-205639_gemma-4-e4b-qat_seed7 | Gemma 4 E4B QAT | seed7 | 8192 | research | 97.5 | 5 | 5 |  | 0.234 | 73.546 | 4779 | 4661 | fact recall 0.95, citation accuracy 1.0 (automatic part) |
| 20261024-205639_gemma-4-e4b-qat_seed7 | Gemma 4 E4B QAT | seed7 | 8192 | vision | 100.0 | 5 | 5 |  | 0.325 | 74.767 | 4807 | 4349 |  |
| 20261024-205639_gemma-4-e4b-qat_seed7 | Gemma 4 E4B QAT | seed7 | 8192 | speed |  | 3 | 3 |  | 0.167 | 74.294 | 4779 | 4861 | generation 74.294 tok/s; long input first token 1.044 s |
| 20261024-205639_gemma-4-e4b-qat_seed7 | Gemma 4 E4B QAT | seed7 | 8192 | headroom |  | 0 | 1 |  | 0.095 | 100.851 | 4807 | 4397 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-210723_qwen3.5-9b_ctx16k | Qwen3.5 9B | ctx16k | 16384 | tools | 96.7 | 29 | 30 |  | 0.223 | 53.983 | 7339 | 6019 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 3/4 |
| 20261024-210723_qwen3.5-9b_ctx16k | Qwen3.5 9B | ctx16k | 16384 | research | 100.0 | 5 | 5 |  | 0.438 | 53.197 | 7337 | 3287 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261024-210723_qwen3.5-9b_ctx16k | Qwen3.5 9B | ctx16k | 16384 | speed |  | 3 | 3 |  | 0.239 | 53.501 | 7339 | 4286 | generation 53.501 tok/s; long input first token 1.477 s |
| 20261024-210723_qwen3.5-9b_ctx16k | Qwen3.5 9B | ctx16k | 16384 | headroom |  | 0 | 1 |  | 0.305 | 54.156 | 7330 | 3016 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-212052_gemma-4-e4b-qat_ctx16k | Gemma 4 E4B QAT | ctx16k | 16384 | tools | 86.7 | 26 | 30 |  | 0.148 | 72.872 | 4930 | 5783 | valid call format 100%; single 10/10, no_tool 4/4, arguments 3/4, chain 8/8, recovery 1/4 |
| 20261024-212052_gemma-4-e4b-qat_ctx16k | Gemma 4 E4B QAT | ctx16k | 16384 | research | 100.0 | 5 | 5 |  | 0.233 | 73.666 | 4929 | 5187 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261024-212052_gemma-4-e4b-qat_ctx16k | Gemma 4 E4B QAT | ctx16k | 16384 | speed |  | 3 | 3 |  | 0.16 | 74.376 | 4929 | 5389 | generation 74.376 tok/s; long input first token 1.061 s |
| 20261024-212052_gemma-4-e4b-qat_ctx16k | Gemma 4 E4B QAT | ctx16k | 16384 | headroom |  | 0 | 1 |  | 0.15 | 92.728 | 4929 | 5162 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-212632_qwen3.5-9b_ctx32k | Qwen3.5 9B | ctx32k | 32768 | tools | 96.7 | 29 | 30 |  | 0.222 | 54.005 | 7868 | 6072 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 3/4 |
| 20261024-212632_qwen3.5-9b_ctx32k | Qwen3.5 9B | ctx32k | 32768 | research | 100.0 | 5 | 5 |  | 0.456 | 53.407 | 7866 | 2958 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261024-212632_qwen3.5-9b_ctx32k | Qwen3.5 9B | ctx32k | 32768 | speed |  | 3 | 3 |  | 0.244 | 53.503 | 7867 | 4373 | generation 53.503 tok/s; long input first token 1.477 s |
| 20261024-212632_qwen3.5-9b_ctx32k | Qwen3.5 9B | ctx32k | 32768 | headroom |  | 0 | 1 |  | 0.308 | 54.612 | 7833 | 2728 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261024-213946_gemma-4-e4b-qat_ctx32k | Gemma 4 E4B QAT | ctx32k | 32768 | tools | 86.7 | 26 | 30 |  | 0.149 | 73.045 | 5167 | 5722 | valid call format 100%; single 10/10, no_tool 4/4, arguments 3/4, chain 8/8, recovery 1/4 |
| 20261024-213946_gemma-4-e4b-qat_ctx32k | Gemma 4 E4B QAT | ctx32k | 32768 | research | 100.0 | 5 | 5 |  | 0.231 | 73.853 | 5167 | 5073 | fact recall 1.0, citation accuracy 1.0 (automatic part) |
| 20261024-213946_gemma-4-e4b-qat_ctx32k | Gemma 4 E4B QAT | ctx32k | 32768 | speed |  | 3 | 3 |  | 0.158 | 74.59 | 5167 | 5330 | generation 74.59 tok/s; long input first token 1.039 s |
| 20261024-213946_gemma-4-e4b-qat_ctx32k | Gemma 4 E4B QAT | ctx32k | 32768 | headroom |  | 0 | 1 |  | 0.154 | 92.994 | 5167 | 5042 | Docker not reachable; start Docker and SearXNG for a realistic reading |
| 20261205-200331_qwen4-35b-a3b_A | Qwen4 35B-A3B UD-IQ2_XXS | A | 32768 | tools | 96.7 | 29 | 30 |  | 0.612 | 47.802 | 10933 | 496 | valid call format 100%; single 9/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261205-200331_qwen4-35b-a3b_A | Qwen4 35B-A3B UD-IQ2_XXS | A | 32768 | speed |  | 3 | 3 |  | 0.739 | 46.401 | 10931 | 381 | generation 46.401 tok/s; long input first token 3.49 s |
| 20261205-200737_qwen4-35b-a3b_B | Qwen4 35B-A3B UD-IQ2_XXS | B | 32768 | tools | 96.7 | 29 | 30 |  | 0.439 | 59.606 | 11073 | 476 | valid call format 100%; single 9/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261205-200737_qwen4-35b-a3b_B | Qwen4 35B-A3B UD-IQ2_XXS | B | 32768 | speed |  | 3 | 3 |  | 1.388 | 54.475 | 11071 | 493 | generation 55.202 tok/s; long input first token 3.579 s |
| 20261205-201113_qwen4-35b-a3b_best_mtp | Qwen4 35B-A3B UD-IQ2_XXS | best_mtp | 32768 | tools | 96.7 | 29 | 30 |  | 0.652 | 63.373 | 11487 | 423 | valid call format 100%; single 9/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261205-201113_qwen4-35b-a3b_best_mtp | Qwen4 35B-A3B UD-IQ2_XXS | best_mtp | 32768 | speed |  | 3 | 3 |  | 1.918 | 45.024 | 11485 | 370 | generation 45.024 tok/s; long input first token 5.169 s |
| 20261205-201530_qwen4-35b-a3b_best_reason_off | Qwen4 35B-A3B UD-IQ2_XXS | best_reason_off | 32768 | tools | 100.0 | 30 | 30 |  | 0.405 | 60.557 | 11095 | 544 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261205-201530_qwen4-35b-a3b_best_reason_off | Qwen4 35B-A3B UD-IQ2_XXS | best_reason_off | 32768 | speed |  | 3 | 3 |  | 1.892 | 55.131 | 11095 | 608 | generation 52.031 tok/s; long input first token 4.153 s |
| 20261205-201816_qwen4-35b-a3b_best_reason_low | Qwen4 35B-A3B UD-IQ2_XXS | best_reason_low | 32768 | tools | 100.0 | 30 | 30 |  | 0.446 | 59.502 | 11099 | 516 | valid call format 100%; single 10/10, no_tool 4/4, arguments 4/4, chain 8/8, recovery 4/4 |
| 20261205-201816_qwen4-35b-a3b_best_reason_low | Qwen4 35B-A3B UD-IQ2_XXS | best_reason_low | 32768 | speed |  | 3 | 3 |  | 1.095 | 56.278 | 11071 | 556 | generation 56.278 tok/s; long input first token 3.698 s |
| 20261205-202137_qwen3.5-9b_S1_plain | Qwen3.5 9B | S1_plain | 32768 | tools | 83.3 | 25 | 30 |  | 0.22 | 53.842 | 6501 | 6267 | valid call format 100%; single 9/10, no_tool 4/4, arguments 3/4, chain 5/8, recovery 4/4 |
| 20261205-202137_qwen3.5-9b_S1_plain | Qwen3.5 9B | S1_plain | 32768 | speed |  | 3 | 3 |  | 0.146 | 53.399 | 6499 | 6473 | generation 53.399 tok/s; long input first token 1.112 s |
| 20261205-202829_qwen3.5-9b-mtp_S1_mtp | Qwen3.5 9B + MTP draft | S1_mtp | 32768 | tools | 83.3 | 25 | 30 |  | 0.217 | 89.752 | 7823 | 4996 | valid call format 100%; single 9/10, no_tool 4/4, arguments 3/4, chain 5/8, recovery 4/4 |
| 20261205-202829_qwen3.5-9b-mtp_S1_mtp | Qwen3.5 9B + MTP draft | S1_mtp | 32768 | speed |  | 3 | 3 |  | 0.141 | 84.615 | 7821 | 5214 | generation 86.569 tok/s; long input first token 1.173 s |
