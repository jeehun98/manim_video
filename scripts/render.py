import argparse, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EPISODES = {"20": ("episodes/20_softmax_attention_finale/scene.py", "SoftmaxAttentionFinale"), "19": ("episodes/19_softmax_entropy/scene.py", "SoftmaxEntropy"), "18": ("episodes/18_softmax_lse/scene.py", "SoftmaxLSE"), "17": ("episodes/17_softmax_sigmoid/scene.py", "SoftmaxSigmoid"), "16": ("episodes/16_softmax_jacobian/scene.py", "SoftmaxJacobian"), "15": ("episodes/15_softmax_temperature/scene.py", "SoftmaxTemperature"), "14": ("episodes/14_softmax_ratio/scene.py", "SoftmaxRatio"), "13": ("episodes/13_softmax_shift/scene.py", "SoftmaxShift"), "12": ("episodes/12_softmax_intro/scene.py", "SoftmaxIntroduction"), "11": ("episodes/11_sigmoid_finale/scene.py", "SigmoidFinale"), "10": ("episodes/10_sigmoid_cdf/scene.py", "SigmoidCDF"), "09": ("episodes/09_sigmoid_distribution/scene.py", "SigmoidDistribution"), "08": ("episodes/08_sigmoid_saturation/scene.py", "SigmoidSaturation"), "07": ("episodes/07_sigmoid_derivative/scene.py", "SigmoidDerivative"), "06": ("episodes/06_sigmoid_intro/scene.py", "SigmoidIntroduction"), "05": ("episodes/05_computation_simplification/scene.py", "ComputationSimplification"), "04": ("episodes/04_irreversibility/scene.py", "Irreversibility"), "03": ("episodes/03_relu_change_magnitude/scene.py", "ReLUChangeMagnitude"), "01": ("episodes/01_relu/scene.py", "ReLUIntroduction"), "02": ("episodes/02_relu_information_loss/scene.py", "ReLUInformationLoss"), "legacy": ("archive/relu_short.py", "ReLUShort")}
EPISODES["ssm01"] = ("episodes/ssm01_matrix_memory/scene.py", "StateSpaceFilm")
EPISODES["weightdecay01"] = ("episodes/weightdecay01_memory_to_rule/scene.py", "Shot01")
EPISODES["hopfield02"] = ("episodes/hopfield02_attention/scene.py", "HopfieldFilm")
EPISODES["poincare01"] = ("episodes/poincare01_hierarchy/scene.py", "PoincareFilm")
EPISODES["rope01"] = ("episodes/rope01_complex_rotation/scene.py", "RopeFilm")
EPISODES["euler02"] = ("episodes/euler02_power_balance/scene.py", "Shot01")
EPISODES["projective01"] = ("episodes/projective01_infinity_line/scene.py", "Shot01")
EPISODES["born01"] = ("episodes/born01_projection_probability/scene.py", "Shot01")
EPISODES["inner01"] = ("episodes/inner01_function_orthogonality/scene.py", "Shot01")

EPISODES["corr01"] = ("episodes/corr01_angle/scene.py", "Shot01")
EPISODES["variance01"] = ("episodes/variance01_lost_dimension/scene.py", "Shot01")
EPISODES["pca01"] = ("episodes/pca01_covariance_noise/scene.py", "Shot01")
EPISODES["wigner01"] = ("episodes/wigner01_semicircle/scene.py", "Shot01")
EPISODES["delta01"] = ("episodes/delta01_infinity_compression/scene.py", "Shot01")
EPISODES["transcendental01"] = ("episodes/transcendental01_euler_pi/scenes/01/scene.py", "Transcendental01")
EPISODES["pi01"] = ("episodes/pi01_bbp/scene.py", "Shot01")
EPISODES["complex02"] = ("episodes/complex02_holomorphic/scenes/01/scene.py", "Shot01")
EPISODES["riemann01"] = ("episodes/riemann01_prime_waves/scene.py", "Shot01")
EPISODES["coprime01"] = ("episodes/coprime01_visible_lattice/scene.py", "Shot01")
EPISODES["normal01"] = ("episodes/normal01_pi_statistics/scene.py", "Shot01")
EPISODES["mod01"] = ("episodes/mod01_residue_arithmetic/scene.py", "Shot01")
EPISODES["padic01"] = ("episodes/padic01_local_global/scene.py", "Shot01")
EPISODES["freivalds01"] = ("episodes/freivalds01_random_verification/scene.py", "Shot01")
EPISODES["bernoulli01"] = ("episodes/bernoulli01_estimation/scene.py", "Shot01")
EPISODES["solitary01"] = ("episodes/solitary01_kdv/scene.py", "SolitaryWaveShort")
EPISODES["unity01"] = ("episodes/unity01_roots/scene.py", "Shot01")
EPISODES["irrational01"] = ("episodes/irrational01_boundaries/scene.py", "Shot01")
EPISODES["genfunc02"] = ("episodes/genfunc02_catalan/scene.py", "Shot01")
EPISODES["score01"] = ("episodes/score01_distribution_flow/scene.py", "Shot01")
EPISODES["softmax01"] = ("episodes/softmax01_mathematical_world/scene.py", "Shot01")
EPISODES["genfunc01"] = ("episodes/genfunc01_dice/scene.py", "Shot01")
EPISODES["detsum01"] = ("episodes/detsum01_birth_to_algorithm/scenes/01/scene.py", "Shot01")
EPISODES["csat22"] = ("episodes/csat22_sequence_count/scene.py", "Shot01")
EPISODES["csat21"] = ("episodes/csat21_largest_root/scene.py", "Shot01")
EPISODES["csat20"] = ("episodes/csat20_exp_log_intersection/scene.py", "Shot01")
EPISODES["csat19"] = ("episodes/csat19_tangent_intercept/scene.py", "Shot01")
EPISODES["csat18"] = ("episodes/csat18_arithmetic_steps/scene.py", "Shot01")
EPISODES["csat17"] = ("episodes/csat17_restore_function/scene.py", "Shot01")
EPISODES["csat16"] = ("episodes/csat16_exponential_equation/scene.py", "Shot01")
EPISODES["csat15"] = ("episodes/csat15_absolute_cubic/scene.py", "Shot01")
EPISODES["csat14"] = ("episodes/csat14_cosine_roots/scene.py", "Shot01")
EPISODES["csat13"] = ("episodes/csat13_area_derivative/scene.py", "Shot01")
EPISODES["csat12"] = ("episodes/csat12_geometric_ratio/scene.py", "Shot01")
EPISODES["csat11"] = ("episodes/csat11_limit_linear/scene.py", "Shot01")
EPISODES["csat10"] = ("episodes/csat10_log_substitution/scene.py", "Shot01")
EPISODES["csat09"] = ("episodes/csat09_velocity_position/scene.py", "Shot01")
EPISODES["csat08"] = ("episodes/csat08_cosine_law/scene.py", "Shot01")
EPISODES["csat07"] = ("episodes/csat07_cubic_extrema/scene.py", "Shot01")
EPISODES["csat06"] = ("episodes/csat06_trig_sign/scene.py", "Shot01")
EPISODES["csat05"] = ("episodes/csat05_product_rule/scene.py", "Shot01")
EPISODES["csat04"] = ("episodes/csat04_one_sided_limits/scene.py", "Shot01")
EPISODES["csat03"] = ("episodes/csat03_sigma/scene.py", "Shot01")
EPISODES["csat02"] = ("episodes/csat02_derivative/scene.py", "Shot01")
EPISODES["csat01"] = ("episodes/csat01_exponent/scene.py", "Shot01")
EPISODES["benford01"] = ("episodes/benford01_log_intervals/scenes/01/scene.py", "Shot01")
EPISODES["fft01"] = ("episodes/fft01_butterfly/scene.py", "Shot01")
EPISODES["deteff01"] = ("episodes/deteff01_gaussian_elimination/scene.py", "Shot01")
EPISODES["gamma01"] = ("episodes/gamma01_factorial_extension/scene.py", "Shot01")
EPISODES["detperm01"] = ("episodes/detperm01_permutation_sign/scene.py", "Shot01")
EPISODES["detgeom01"] = ("episodes/detgeom01_area_orientation/scene.py", "Shot01")
EPISODES["euclid01"] = ("episodes/euclid01_invariant_complexity/scene.py", "Shot01")
EPISODES["analysisdyn01"] = ("episodes/analysisdyn01_change_to_behavior/scene.py", "Shot01")
EPISODES["probmodel01"] = ("episodes/probmodel01_collective_behavior/scene.py", "Shot01")
EPISODES["fermat01"] = ("episodes/fermat01_modularity/scene.py", "Shot01")
EPISODES["mathlang01"] = ("episodes/mathlang01_formal_language/scene.py", "Shot01")
EPISODES["sqrt01"] = ("episodes/sqrt01_root_existence/scene.py", "RootExistence")
EPISODES["perspective01"] = ("episodes/perspective01_analysis_algebra/scene.py", "Shot01")
EPISODES["ecc01"] = ("episodes/ecc01_geometry/scene.py", "EllipticCurveCryptography")
EPISODES["fta01"] = ("episodes/fta01_complex_roots/scene.py", "Shot01")
EPISODES["galois01"] = ("episodes/galois01_quintic/scene.py", "Shot01")
EPISODES["invariant01"] = ("episodes/invariant01_fifteen/scene.py", "Shot01")
EPISODES["commute01"] = ("episodes/commute01_rotation/scene.py", "Shot01")
EPISODES["quotient01"] = ("episodes/quotient01_grouping/scene.py", "Shot01")
EPISODES["square01"] = ("episodes/square01_area_derivative/scenes/01/scene.py", "Shot01")
EPISODES["energy01"] = ("episodes/energy01_force_gradient/scenes/01/scene.py", "Shot01")
EPISODES["harmonic01"] = ("episodes/harmonic01_small_oscillations/scenes/01/scene.py", "Shot01")
EPISODES["taylor01"] = ("episodes/taylor01_local_geometry/scenes/01/scene.py", "Shot01")
EPISODES["conv01"] = ("episodes/conv01_fourier_basis/scenes/01/scene.py", "Shot01")
EPISODES["egeom01"] = ("episodes/egeom01_area_inverse/scene.py", "EAreaGeometry")
EPISODES["log01"] = ("episodes/log01_ratio_area/scene.py", "LogRatioGeometry")
EPISODES["trig01"] = ("episodes/trig01_rotation_addition/scene.py", "TrigAdditionGeometry")
EPISODES["gpu01"] = ("episodes/gpu01_formula_to_gpu/scene.py", "FormulaToGPU")
EPISODES["reggeom01"] = ("episodes/reggeom01_lp_geometry/animation.py", "RegularizationExplained")
EPISODES["reggeom01v"] = ("episodes/reggeom01_lp_geometry/animation.py", "RegularizationExplained")
EPISODES["discriminant01"] = ("episodes/discriminant01_geometry/scene.py", "DG01Intro")
EPISODES["newton01"] = ("episodes/newton01_local_linear/scene.py", "NW01Intro")
EPISODES["lhopital01"] = ("episodes/lhopital01_relative_change/scene.py", "LH01Intro")
EPISODES["gpu02"] = ("episodes/gpu02_warp/scene.py", "WarpIntroduction")
EPISODES["gpu03"] = ("episodes/gpu03_memory_access/scene.py", "MemoryAccessIntroduction")

EPISODES["gpu04"] = ("episodes/gpu04_memory_spaces/scene.py", "MemorySpacesIntroduction")

EPISODES["gpu05"] = ("episodes/gpu05_naive_gemm/scene.py", "NaiveGEMMIntroduction")

EPISODES["gpu06"] = ("episodes/gpu06_tiled_gemm/scene.py", "TiledGEMMIntroduction")

EPISODES["gpu07"] = ("episodes/gpu07_tile_size/scene.py", "TileSizeIntroduction")

EPISODES["gpu08"] = ("episodes/gpu08_register_occupancy/scene.py", "RegisterOccupancyIntroduction")

EPISODES["gpu09"] = ("episodes/gpu09_bank_conflict/scene.py", "BankConflictIntroduction")
EPISODES["la01"] = ("episodes/la01_matrix_relations/scene.py", "MatrixRelations")
EPISODES["la02"] = ("episodes/la02_matrix_vector_product/scene.py", "MatrixVectorProduct")
EPISODES["la03"] = ("episodes/la03_matrix_paths/scene.py", "MatrixPaths")
EPISODES["la04"] = ("episodes/la04_repeated_patterns/scene.py", "RepeatedPatterns")
EPISODES["la05"] = ("episodes/la05_pattern_filter/scene.py", "PatternFilter")
EPISODES["la06"] = ("episodes/la06_nullspace/scene.py", "Nullspace")
EPISODES["la07"] = ("episodes/la07_independence/scene.py", "Independence")
EPISODES["la08"] = ("episodes/la08_rank/scene.py", "Rank")
EPISODES["la09"] = ("episodes/la09_rank_factorization/scene.py", "RankFactorization")

EPISODES["la10"] = ("episodes/la10_svd_channels/scene.py", "SVDChannels")

EPISODES["svd01"] = ("episodes/svd01_optimal_forgetting/scene.py", "SVD01")
EPISODES["svd02"] = ("episodes/svd02_difference_survival/scene.py", "SVD02")
EPISODES["svd03"] = ("episodes/svd03_sensitivity_map/scene.py", "SVD03")
EPISODES["svd04"] = ("episodes/svd04_independent_questions/scene.py", "SVD04")
EPISODES["svd05"] = ("episodes/svd05_ellipse_extrema/scene.py", "SVD05")
EPISODES["svd06"] = ("episodes/svd06_condition_number/scene.py", "SVD06ConditionNumber")
EPISODES["svd07"] = ("episodes/svd07_inverse_error/scene.py", "SVD07InverseError")
EPISODES["svd08"] = ("episodes/svd08_near_parallel_lines/scene.py", "SVD08NearParallelLines")
EPISODES["svd09"] = ("episodes/svd09_singular_matrix/scene.py", "SVD09SingularMatrix")
EPISODES["svd10"] = ("episodes/svd10_null_space/scene.py", "SVD10NullSpace")
EPISODES["svd11"] = ("episodes/svd11_rank/scene.py", "SVD11Rank")
EPISODES["svd12"] = ("episodes/svd12_pseudoinverse/scene.py", "SVD12Pseudoinverse")
EPISODES["svd13"] = ("episodes/svd13_low_rank_approximation/scene.py", "SVD13LowRankApproximation")
EPISODES["svd14"] = ("episodes/svd14_image_compression/scene.py", "SVD14ImageCompression")
EPISODES["svd15"] = ("episodes/svd15_best_rank_k/scene.py", "SVD15BestRankK")
EPISODES["svd16"] = ("episodes/svd16_rank_choice/scene.py", "SVD16RankChoice")
EPISODES["svd17"] = ("episodes/svd17_finale/scene.py", "SVD17Finale")
EPISODES["eml01"] = ("episodes/eml01_single_operator/scene.py", "EMLSingleOperator")
EPISODES["eml02"] = ("episodes/eml02_log_tree/scene.py", "EMLLogTree")
EPISODES["eml03"] = ("episodes/eml03_addition_graph/scene.py", "EMLAdditionGraph")
EPISODES["eml04"] = ("episodes/eml04_primitive_finale/scene.py", "EMLPrimitiveFinale")
EPISODES["flash01"] = ("episodes/flash01_attention_storage/scene.py", "FlashAttentionStorage")
EPISODES["flash02"] = ("episodes/flash02_io_awareness/scene.py", "FlashAttentionIO")
EPISODES["flash03"] = ("episodes/flash03_online_softmax/scene.py", "OnlineSoftmax")
EPISODES["flash04"] = ("episodes/flash04_output_accumulator/scene.py", "AttentionOutputAccumulator")
EPISODES["flash05"] = ("episodes/flash05_finale/scene.py", "FlashAttentionFinale")
EPISODES["quant01"] = ("episodes/quant01_what_is_quantization/scene.py", "WhatIsQuantization")
EPISODES["quant02"] = ("episodes/quant02_bits_and_levels/scene.py", "BitsAndLevels")
EPISODES["quant03"] = ("episodes/quant03_scale/scene.py", "QuantizationScale")
EPISODES["quant04"] = ("episodes/quant04_zero_point/scene.py", "QuantizationZeroPoint")
EPISODES["quant05"] = ("episodes/quant05_quantization_error/scene.py", "QuantizationError")
EPISODES["quant06"] = ("episodes/quant06_outlier/scene.py", "QuantizationOutlier")
EPISODES["quant07"] = ("episodes/quant07_int8_memory/scene.py", "INT8Memory")
EPISODES["quant08"] = ("episodes/quant08_quantized_matmul/scene.py", "QuantizedMatMul")
EPISODES["quant09"] = ("episodes/quant09_weight_vs_activation/scene.py", "WeightVsActivation")
EPISODES["quant10"] = ("episodes/quant10_ptq_vs_qat/scene.py", "PTQvsQAT")
EPISODES["quant11"] = ("episodes/quant11_binary_ternary/scene.py", "BinaryTernaryNetworks")
EPISODES["prune01"] = ("episodes/prune01_zero_weights/scene.py", "ZeroWeights")
EPISODES["prune02"] = ("episodes/prune02_why_not_10x/scene.py", "WhyNotTenTimes")
EPISODES["prune03"] = ("episodes/prune03_why_2_4/scene.py", "WhyTwoOfFour")
EPISODES["prune04"] = ("episodes/prune04_hardware_aware/scene.py", "HardwareAwareOptimization")
EPISODES["exit01"] = ("episodes/exit01_early_exit/scene.py", "EarlyExit")
EPISODES["exit02"] = ("episodes/exit02_token_pruning/scene.py", "TokenPruning")
EPISODES["exit03"] = ("episodes/exit03_moe_active_parameters/scene.py", "MixtureOfExperts")
EPISODES["exit04"] = ("episodes/exit04_kv_cache/scene.py", "KVCache")
EPISODES["gpuops01"] = ("episodes/gpuops01_fma/scene.py", "GPUFMAIntroduction")
EPISODES["gpuops02"] = ("episodes/gpuops02_constant_folding/scene.py", "GPUConstantFolding")
EPISODES["gpuops03"] = ("episodes/gpuops03_loop_unrolling/scene.py", "GPULoopUnrolling")
EPISODES["gpuops04"] = ("episodes/gpuops04_warp_scheduling/scene.py", "GPUWarpScheduling")
EPISODES["gpuops05"] = ("episodes/gpuops05_epilogue_fusion/scene.py", "GPUEpilogueFusion")
EPISODES["gpuops06"] = ("episodes/gpuops06_reduction_fusion/scene.py", "GPUReductionFusion")
EPISODES["gpuops07"] = ("episodes/gpuops07_softmax_fusion/scene.py", "GPUSoftmaxFusion")
EPISODES["gpuops08"] = ("episodes/gpuops08_register_pressure/scene.py", "GPURegisterPressure")
EPISODES["gpuops09"] = ("episodes/gpuops09_relu_memory_fusion/scene.py", "GPUReLUMemoryFusion")
EPISODES["gpuops10"] = ("episodes/gpuops10_softmax_parallel/scene.py", "GPUSoftmaxParallel")
EPISODES["gpuops11"] = ("episodes/gpuops11_softmax_cross_entropy/scene.py", "GPUSoftmaxCrossEntropy")
EPISODES["gpuops12"] = ("episodes/gpuops12_dropout_rng/scene.py", "GPUDropoutRNG")
EPISODES["gpuops13"] = ("episodes/gpuops13_layernorm/scene.py", "GPULayerNorm")
EPISODES["nnmath01"] = ("episodes/nnmath01_intrinsic_dimension/scene.py", "NeuralMathIntrinsicDimension")
EPISODES["nnmath02"] = ("episodes/nnmath02_overparameterization_geometry/scene.py", "NeuralMathOverparameterization")
EPISODES["nnmath03"] = ("episodes/nnmath03_parameter_symmetry/scene.py", "NeuralMathParameterSymmetry")
EPISODES["nnmath04"] = ("episodes/nnmath04_mode_connectivity/scene.py", "NeuralMathModeConnectivity")
EPISODES["nnmath05"] = ("episodes/nnmath05_hessian_spectrum/scene.py", "NeuralMathHessianSpectrum")
EPISODES["nnmath06"] = ("episodes/nnmath06_flatness_generalization/scene.py", "NeuralMathFlatnessGeneralization")
EPISODES["nnmath07"] = ("episodes/nnmath07_double_descent/scene.py", "NeuralMathDoubleDescent")
EPISODES["nnmath08"] = ("episodes/nnmath08_optimization_implicit_bias/scene.py", "NeuralMathOptimizationImplicitBias")
EPISODES["nnmath09"] = ("episodes/nnmath09_beyond_loss_value/scene.py", "NeuralMathBeyondLossValue")
EPISODES["nnmath10"] = ("episodes/nnmath10_overparameterization_compressibility/scene.py", "NeuralMathOverparameterizationCompressibility")
EPISODES["nnmath11"] = ("episodes/nnmath11_series_finale/scene.py", "NeuralMathSeriesFinale")
EPISODES["nnmath2p01"] = ("episodes/nnmath2p01_neural_collapse/scene.py", "NeuralMathPart2NeuralCollapse")
EPISODES["nnmath2p02"] = ("episodes/nnmath2p02_superposition/scene.py", "NeuralMathPart2Superposition")
EPISODES["nnmath2p03"] = ("episodes/nnmath2p03_polysemanticity/scene.py", "NeuralMathPart2Polysemanticity")
EPISODES["nnmath2p04"] = ("episodes/nnmath2p04_identifiability/scene.py", "NeuralMathPart2Identifiability")
EPISODES["nnmath2p05"] = ("episodes/nnmath2p05_causal_intervention/scene.py", "NeuralMathPart2CausalIntervention")
EPISODES["nnmath2p06"] = ("episodes/nnmath2p06_grokking/scene.py", "NeuralMathPart2Grokking")
EPISODES["nnmath2p07"] = ("episodes/nnmath2p07_feature_vs_lazy/scene.py", "NeuralMathPart2FeatureLazy")
EPISODES["nnmath2p08"] = ("episodes/nnmath2p08_spectral_bias/scene.py", "NeuralMathPart2SpectralBias")
EPISODES["nnmath2p09"] = ("episodes/nnmath2p09_edge_of_stability/scene.py", "NeuralMathPart2EdgeOfStability")
EPISODES["nnmath2p09a"] = ("episodes/nnmath2p09a_stability_boundary/scene.py", "NeuralMathPart2StabilityBoundary")
EPISODES["nnmath2p09b"] = ("episodes/nnmath2p09b_edge_dynamics/scene.py", "NeuralMathPart2EdgeDynamics")
EPISODES["nnmath2p10"] = ("episodes/nnmath2p10_catapult/scene.py", "NeuralMathPart2Catapult")
EPISODES["nnmath2p11"] = ("episodes/nnmath2p11_benign_overfitting/scene.py", "NeuralMathPart2BenignOverfitting")
EPISODES["nnmath2p12"] = ("episodes/nnmath2p12_mode_connectivity/scene.py", "NeuralMathPart2ModeConnectivity")
EPISODES["dist01"] = ("episodes/dist01_what_is_distribution/scene.py", "WhatIsDistribution")
EPISODES["dist02"] = ("episodes/dist02_where_is_center/scene.py", "WhereIsCenter")
EPISODES["dist03"] = ("episodes/dist03_what_is_variance/scene.py", "WhatIsVariance")
EPISODES["dist04"] = ("episodes/dist04_same_mean_variance/scene.py", "SameMomentsDifferentDistributions")
EPISODES["dist05"] = ("episodes/dist05_two_variables/scene.py", "TwoVariablesTogether")
EPISODES["dist06"] = ("episodes/dist06_covariance/scene.py", "WhatIsCovariance")
EPISODES["dist07"] = ("episodes/dist07_covariance_direction/scene.py", "CovarianceDirection")
EPISODES["dist08"] = ("episodes/dist08_eigen_directions/scene.py", "CovarianceEigenDirections")
EPISODES["dist09"] = ("episodes/dist09_pca_finale/scene.py", "WhyMatrixAndPCA")
EPISODES["dist10"] = ("episodes/dist10_mahalanobis_distance/scene.py", "DistributionSetsDistance")
EPISODES["dist11"] = ("episodes/dist11_gaussian_ellipse/scene.py", "WhyGaussianEllipse")
EPISODES["dist12"] = ("episodes/dist12_gaussian_generation/scene.py", "GaussianFromOneCircle")
EPISODES["dist13"] = ("episodes/dist13_gaussian_mixture/scene.py", "GaussianMixtureDiscovery")
EPISODES["dist14"] = ("episodes/dist14_responsibility/scene.py", "ResponsibilityDiscovery")
EPISODES["dist15"] = ("episodes/dist15_latent_variable/scene.py", "LatentVariableDiscovery")
EPISODES["dist16"] = ("episodes/dist16_expectation_maximization/scene.py", "ExpectationMaximizationDiscovery")
EPISODES["dist17"] = ("episodes/dist17_elbo/scene.py", "ELBOFootsteps")
EPISODES["dist17_local"] = ("episodes/dist17_local_optimum/scene.py", "LocalOptimumDiscovery")
EPISODES["dist17_singularity"] = ("episodes/dist17_gmm_singularity/scene.py", "GMMSingularityDiscovery")

EPISODES["dist17_2"] = ("episodes/dist17_2_singularity_explained/scene.py", "SingularityExplained")

EPISODES["info01"] = ("episodes/info01_eliminating_possibilities/scene.py", "InformationEliminates")

EPISODES["info02"] = ("episodes/info02_prior_probability/scene.py", "PriorProbabilityInformation")

EPISODES["info03"] = ("episodes/info03_multiplication_depth/scene.py", "MultiplicationDepth")

EPISODES["info04"] = ("episodes/info04_expected_information/scene.py", "ExpectedInformation")

EPISODES["info05"] = ("episodes/info05_predictable_cost/scene.py", "PredictableBitCosts")

EPISODES["info06"] = ("episodes/info06_wrong_price/scene.py", "WrongProbabilityPrice")

EPISODES["info07"] = ("episodes/info07_extra_bill/scene.py", "ExtraPredictionBill")

EPISODES["info08"] = ("episodes/info08_known_bit/scene.py", "AlreadyKnownBit")

EPISODES["info09"] = ("episodes/info09_same_input/scene.py", "SameInputProcessing")

EPISODES["info10"] = ("episodes/info10_typical_worlds/scene.py", "TypicalWorlds")

EPISODES["info11"] = ("episodes/info11_density_shell/scene.py", "DensityShell")
EPISODES["info12"] = ("episodes/info12_landauer/scene.py", "LandauerErasure")
EPISODES["info13"] = ("episodes/info13_uncompute/scene.py", "ReversibleUncompute")
EPISODES["info14"] = ("episodes/info14_maxwell_demon/scene.py", "MaxwellDemon")
EPISODES["info15"] = ("episodes/info15_szilard_engine/scene.py", "SzilardEngine")
EPISODES["info16"] = ("episodes/info16_no_free_lunch/scene.py", "NoFreeLunch")

EPISODES["science01"] = ("episodes/science01_dark_matter/scene.py", "DarkMatterDiscovery")

EPISODES["science02"] = ("episodes/science02_gravitational_lensing/scene.py", "GravitationalLensingDiscovery")

EPISODES["science03"] = ("episodes/science03_bullet_cluster/scene.py", "BulletClusterDiscovery")

EPISODES["science04"] = ("episodes/science04_virial_theorem/scene.py", "VirialMassDiscovery")

EPISODES["science05"] = ("episodes/science05_gravitational_collapse/scene.py", "CollapseVirialization")

EPISODES["science06"] = ("episodes/science06_turnaround/scene.py", "TurnaroundDiscovery")

EPISODES["science07"] = ("episodes/science07_half_radius/scene.py", "HalfRadiusDiscovery")

EPISODES["science08"] = ("episodes/science08_density_growth/scene.py", "DensityGrowthDiscovery")

EPISODES["science09"] = ("episodes/science09_flat_galaxies/scene.py", "FlatGalaxyDiscovery")

EPISODES["science10"] = ("episodes/science10_cosmic_void/scene.py", "CosmicVoidDiscovery")

EPISODES["science11"] = ("episodes/science11_icecube_neutrino/scene.py", "IceCubeNeutrinoDiscovery")

EPISODES["science12"] = ("episodes/science12_neutrino_telescope/scene.py", "NeutrinoTelescopeDiscovery")

EPISODES["science13"] = ("episodes/science13_ligo_interferometer/scene.py", "LIGOInterferometerDiscovery")
EPISODES["science14"] = ("episodes/science14_attosecond_pulses/scene.py", "AttosecondPulseDiscovery")
EPISODES["science15"] = ("episodes/science15_hopfield_memory/scene.py", "HopfieldMemoryDiscovery")
EPISODES["diffusion01"] = ("episodes/diffusion01_noise/scene.py", "DiffusionNoiseShort")
EPISODES["complexflow01"] = ("episodes/complex_flow01/scene.py", "ComplexFlowShort")
EPISODES["complexflow02"] = ("episodes/complex_flow02/scene.py", "JoukowskiShort")
EPISODES["antman01"] = ("episodes/antman01_hydrogen/scene.py", "HydrogenShort")
EPISODES["turing01"] = ("episodes/turing01_patterns/scene.py", "TuringShort")
<<<<<<< HEAD
EPISODES["koopman01"] = ("episodes/koopman01_lift/scene.py", "KoopmanShort")
EPISODES["bloom01"] = ("episodes/bloom01_filter/scene.py", "BloomShort")
=======
<<<<<<< HEAD
EPISODES["blackhole01"] = ("episodes/blackhole01_radius/scene.py", "RadiusShort")
=======
>>>>>>> e85e0767a107f9147a078335249ca755153a28cd
>>>>>>> 6ea0fcf3aec960d39d28623cea00749415914df3
>>>>>>> 01b9569417beb703fca341b5d72dff3754517016
EPISODES["science16"] = ("episodes/science16_chiral_amplification/scene.py", "ChiralAmplificationDiscovery")
EPISODES["science17"] = ("episodes/science17_why_chiral_nobel/scene.py", "WhyChiralNobel")
EPISODES["science18"] = ("episodes/science18_optogenetics/scene.py", "OptogeneticsDiscovery")
EPISODES["science19"] = ("episodes/science19_kakeya_dimension/scene.py", "KakeyaDimensionDiscovery")
EPISODES["science20"] = ("episodes/science20_superluminal_expansion/scene.py", "SuperluminalExpansionDiscovery")

EPISODES["act01"] = ("episodes/act01_relu_geometry/scene.py", "ReLUGeometry")
EPISODES["nnmath12"] = ("episodes/nnmath12_parameter_symmetry_quotient/scene.py", "NeuralMathPermutationQuotient")
EPISODES["nnmath13"] = ("episodes/nnmath13_gradient_dynamics/scene.py", "NeuralMathGradientDynamics")
EPISODES["nnmath14"] = ("episodes/nnmath14_hessian_flat_directions/scene.py", "NeuralMathHessianFlatDirections")


EPISODES["discover01"] = ("episodes/discover01_prime_count/scene.py", "PrimeCountDiscovery")
EPISODES["golden01"] = ("episodes/golden01_fixed_point/scene.py", "GoldenRatioShort")
EPISODES["discover02"] = ("episodes/discover02_euler_product/scene.py", "EulerProductDiscovery")
EPISODES["discover03"] = ("episodes/discover03_prime_waves/scene.py", "PrimeWavesDiscovery")
EPISODES["discover04"] = ("episodes/discover04_spacing_patterns/scene.py", "SpacingPatternsDiscovery")
EPISODES["discover05"] = ("episodes/discover05_hilbert_polya/scene.py", "HilbertPolyaDiscovery")

EPISODES["discover02_extra"] = ("episodes/discover02_extra_analytic_continuation/scene.py", "AnalyticContinuationDiscovery")

EPISODES["discover06"] = ("episodes/discover06_why_mathematics/scene.py", "WhyMathematicsDiscovery")

EPISODES["calc01"] = ("episodes/calc01_transpose/scene.py", "TransposeCost")
EPISODES["calc02"] = ("episodes/calc02_shared_memory/scene.py", "SharedMemoryTranspose")
EPISODES["calc03"] = ("episodes/calc03_swizzled_layout/scene.py", "SwizzledLayout")
EPISODES["calc04"] = ("episodes/calc04_arithmetic_intensity/scene.py", "ArithmeticIntensity")
EPISODES["calc05"] = ("episodes/calc05_register_pressure/scene.py", "RegisterPressure")
EPISODES["calc06"] = ("episodes/calc06_parallel_reduction/scene.py", "ParallelReduction")
EPISODES["calc07"] = ("episodes/calc07_execution_graph/scene.py", "ExecutionGraph")
EPISODES["calc08"] = ("episodes/calc08_semantic_equivalence/scene.py", "SemanticEquivalence")

EPISODES["aic01"] = ("episodes/aic01_neurons_regex/scene.py", "NeuronsRegex")

EPISODES["aic02"] = ("episodes/aic02_finite_memory/scene.py", "FiniteMemory")

EPISODES["aic03"] = ("episodes/aic03_composable_regex/scene.py", "ComposableRegex")

EPISODES["aic04"] = ("episodes/aic04_equivalent_representations/scene.py", "EquivalentRepresentations")

EPISODES["aic05"] = ("episodes/aic05_thompson_construction/scene.py", "ThompsonConstruction")

EPISODES["aic06"] = ("episodes/aic06_regex_execution/scene.py", "RegexExecution")

EPISODES["aic07"] = ("episodes/aic07_lexing_parsing/scene.py", "LexingParsing")

EPISODES["aic08"] = ("episodes/aic08_ast_to_ir/scene.py", "AstToIR")

EPISODES["aicomp01"] = ("episodes/aicomp01_what_is_ai_compiler/scene.py", "WhatIsAICompiler")

EPISODES["aicomp02"] = ("episodes/aicomp02_framework_compiler_runtime/scene.py", "FrameworkCompilerRuntime")

EPISODES["aicomp03"] = ("episodes/aicomp03_when_compilation_happens/scene.py", "WhenCompilationHappens")

EPISODES["aicomp04"] = ("episodes/aicomp04_graph_capture/scene.py", "GraphCaptureBoundaries")

EPISODES["paradox01"] = ("episodes/paradox01_dropout_half/scene.py", "DropoutHalf")
EPISODES["paradox02"] = ("episodes/paradox02_label_smoothing/scene.py", "LabelSmoothingSimplex")
EPISODES["paradox03"] = ("episodes/paradox03_mixup_rules/scene.py", "MixupRules")
EPISODES["paradox04"] = ("episodes/paradox04_stochastic_depth/scene.py", "StochasticDepthPaths")
EPISODES["paradox05"] = ("episodes/paradox05_model_soups/scene.py", "ModelSoupsGeometry")
EPISODES["paradox06"] = ("episodes/paradox06_born_again/scene.py", "BornAgainNetworks")
EPISODES["paradox07"] = ("episodes/paradox07_sam/scene.py", "SharpnessAwareMinimization")

EPISODES["paradox08"] = ("episodes/paradox08_loss_selection/scene.py", "LossBasedSelection")

EPISODES["paradox09"] = ("episodes/paradox09_numerical_inflation/scene.py", "NumericalFeatureInflation")

EPISODES["nncalc01"] = ("episodes/nncalc01_same_answers/scene.py", "SameAnswersDifferentAlgorithms")
EPISODES["nncalc01_shorts"] = ("episodes/nncalc01_same_answers/scene_shorts.py", "SameAnswersShorts")
EPISODES["nncalc02"] = ("episodes/nncalc02_induction_heads/scene.py", "InductionHeads")
EPISODES["nncalc02_shorts"] = ("episodes/nncalc02_induction_heads/scene.py", "InductionHeadsShorts")
EPISODES["nncalc03"] = ("episodes/nncalc03_patterning/scene.py", "Patterning")
EPISODES["nncalc03_shorts"] = ("episodes/nncalc03_patterning/scene.py", "PatterningShorts")
EPISODES["nncalc04"] = ("episodes/nncalc04_feature_superposition/scene.py", "FeatureSuperposition")
EPISODES["nncalc04_shorts"] = ("episodes/nncalc04_feature_superposition/scene.py", "FeatureSuperpositionShorts")
EPISODES["nncalc05"] = ("episodes/nncalc05_sparse_autoencoders/scene.py", "SparseAutoencoders")
EPISODES["nncalc05_shorts"] = ("episodes/nncalc05_sparse_autoencoders/scene.py", "SparseAutoencodersShorts")
EPISODES["nncalc06"] = ("episodes/nncalc06_circuit_tracing/scene.py", "CircuitTracing")
EPISODES["nncalc06_shorts"] = ("episodes/nncalc06_circuit_tracing/scene.py", "CircuitTracingShorts")
EPISODES["nncalc07"] = ("episodes/nncalc07_probing_intervention/scene.py", "ProbingIntervention")
EPISODES["nncalc07_shorts"] = ("episodes/nncalc07_probing_intervention/scene.py", "ProbingInterventionShorts")
EPISODES["nncalc08"] = ("episodes/nncalc08_finale/scene.py", "InterpretabilityPatterningFinale")
EPISODES["nncalc08_shorts"] = ("episodes/nncalc08_finale/scene.py", "InterpretabilityPatterningFinaleShorts")

EPISODES["learn01"] = ("episodes/learn01_after_accuracy/scene.py", "AfterAccuracy")

EPISODES["matrixtier01"] = ("episodes/matrixtier01_decompositions/scene.py", "MatrixDecompositionTierList")

EPISODES["softmax01"] = ("episodes/softmax01_collapse/scene.py", "SoftmaxCollapse")

EPISODES["mult01"] = ("episodes/mult01_error_parity/scene.py", "MultiplicationErrorParity")

EPISODES["circle01"] = ("episodes/circle01_shared_dynamics/scene.py", "CircleGeometry")

EPISODES["schrodmap01"] = ("episodes/schrodmap01_mathematical_world/scene.py", "MathWorld")

EPISODES["shor01"] = ("episodes/shor01_period_qft/scene.py", "Shot01")

EPISODES["tensor01"] = ("episodes/tensor01_triangle/scene.py", "TriangleShort")

EPISODES["tensor01r"] = ("episodes/tensor01_revised/scene.py", "TriangleRevision")
EPISODES["tensor02"] = ("episodes/tensor02_rank/build.py", "RankDistance")
EPISODES["quantum15"] = ("quantum_series/episodes/ep15_teleportation/build.py", "Teleportation")
EPISODES["quantum14"] = ("quantum_series/episodes/ep14_interference/build.py", "Interference")
EPISODES["tensor03"] = ("episodes/tensor03_width/build.py", "MeanWidth")
EPISODES["tau01"] = ("episodes/tau01_width/build.py", "TauWidth")
EPISODES["flip01"] = ("episodes/flip01_orientation/build.py", "Orientation")
EPISODES["inverse01"] = ("episodes/inverse01_probability/build.py", "ProbabilityInverse")
EPISODES["vote01"] = ("episodes/vote01_arrow/build.py", "VoteArrow")
EPISODES["bhinfo01"] = ("episodes/bhinfo01_paradox/build.py", "BlackHoleInfo")
EPISODES["density01"] = ("quantum_series/episodes/density01_probability/scene.py", "Camera")
EPISODES["spin01"] = ("quantum_series/episodes/spin01_measurement/scene.py", "Camera")
EPISODES["bloch01"] = ("quantum_series/episodes/bloch01_disk/scene.py", "Camera")
EPISODES["jacobian01"] = ("episodes/jacobian01_local_linearization/scene.py", "JacobianShort")
EPISODES["inverse02"] = ("episodes/inverse02_observation/scene.py", "InverseShort")
EPISODES["lens01"] = ("episodes/lens01_flux/scene.py", "LensFluxShort")

def main():
    p = argparse.ArgumentParser()
    quantum_projects = {
        "quantum09": ("ep09_born", "both"), "quantum09_shorts": ("ep09_born", "shorts"),
        "quantum09_longform": ("ep09_born", "longform"),
        "quantum10": ("ep10_davisson_germer", "both"), "quantum10_shorts": ("ep10_davisson_germer", "shorts"),
        "quantum10_longform": ("ep10_davisson_germer", "longform"),
        "quantum11": ("ep11_uncertainty", "both"), "quantum11_shorts": ("ep11_uncertainty", "shorts"),
        "quantum11_longform": ("ep11_uncertainty", "longform"),
        "quantum12": ("ep12_complementarity", "both"), "quantum12_shorts": ("ep12_complementarity", "shorts"),
        "quantum12_longform": ("ep12_complementarity", "longform"),
        "quantum13": ("ep13_equivalence", "longform"),
        "quantum13_longform": ("ep13_equivalence", "longform"),
        "quantum08": ("ep08_schrodinger", "both"), "quantum08_shorts": ("ep08_schrodinger", "shorts"),
        "quantum08_longform": ("ep08_schrodinger", "longform"),
        "quantum07": ("ep07_heisenberg", "both"), "quantum07_shorts": ("ep07_heisenberg", "shorts"),
        "quantum07_longform": ("ep07_heisenberg", "longform"),
        "quantum06": ("ep06_de_broglie", "both"), "quantum06_shorts": ("ep06_de_broglie", "shorts"),
        "quantum06_longform": ("ep06_de_broglie", "longform"),
        "quantum05": ("ep05_franck_hertz", "both"), "quantum05_shorts": ("ep05_franck_hertz", "shorts"),
        "quantum05_longform": ("ep05_franck_hertz", "longform"),
        "quantum01": ("ep01_planck", "both"), "quantum01_shorts": ("ep01_planck", "shorts"),
        "quantum01_longform": ("ep01_planck", "longform"),
        "quantum02": ("ep02_photoelectric", "both"), "quantum02_shorts": ("ep02_photoelectric", "shorts"),
        "quantum02_longform": ("ep02_photoelectric", "longform"),
        "quantum03": ("ep03_rutherford", "both"), "quantum03_shorts": ("ep03_rutherford", "shorts"),
        "quantum03_longform": ("ep03_rutherford", "longform"),
        "quantum04": ("ep04_bohr", "both"), "quantum04_shorts": ("ep04_bohr", "shorts"),
        "quantum04_longform": ("ep04_bohr", "longform"),
        "quantum05": ("ep05_franck_hertz", "both"), "quantum05_shorts": ("ep05_franck_hertz", "shorts"),
        "quantum05_longform": ("ep05_franck_hertz", "longform"),
    }
    projects = {
        "qr01_shorts": ("qr01_new_directions", "shorts"),
        "qr01_longform": ("qr01_new_directions", "longform"),
        "qr02_shorts": ("qr02_triangular_structure/revisions/v2_96s", "shorts"),
        "qr02_longform": ("qr02_triangular_structure/revisions/v2_96s", "longform"),
        "qr03_shorts": ("qr03_diagonal_volume", "shorts"),
        "qr03_longform": ("qr03_diagonal_volume", "longform"),
        "qr04_shorts": ("qr04_qr_vs_svd", "shorts"),
        "qr04_longform": ("qr04_qr_vs_svd", "longform"),
        "qr05_shorts": ("qr05_eigenvalue_iteration", "shorts"),
        "qr05_longform": ("qr05_eigenvalue_iteration", "longform"),
        "qr_closing_longform": ("qr_series_closing", "longform"),
        "qr04_least_squares_shorts": ("qr04_stable_least_squares", "shorts"),
        "qr04_least_squares_longform": ("qr04_stable_least_squares", "longform"),
        "evdsvd01_shorts": ("evdsvd01_names", "shorts"),
        "evdsvd01_longform": ("evdsvd01_names", "longform"),
        "evdsvd02_shorts": ("evdsvd02_conditions/revisions/v2_132s", "shorts"),
        "evdsvd02_longform": ("evdsvd02_conditions/revisions/v2_132s", "longform"),
        "evdsvd03_shorts": ("evdsvd03_structure/revisions/v2_153s", "shorts"),
        "evdsvd03_longform": ("evdsvd03_structure/revisions/v2_153s", "longform"),
        "evdsvd04_shorts": ("evdsvd04_values", "shorts"),
        "evdsvd04_longform": ("evdsvd04_values", "longform"),
        "evdsvd05_shorts": ("evdsvd05_future", "shorts"),
        "evdsvd05_longform": ("evdsvd05_future", "longform"),
        "evdsvd06_shorts": ("evdsvd06_reconstruction", "shorts"),
        "evdsvd06_longform": ("evdsvd06_reconstruction", "longform"),
        "evdsvd07_shorts": ("evdsvd07_inverse", "shorts"),
        "evdsvd07_longform": ("evdsvd07_inverse", "longform"),
        "evdsvd08_shorts": ("evdsvd08_final_choice", "shorts"),
        "evdsvd08_longform": ("evdsvd08_final_choice", "longform"),
    }
    p.add_argument("episode", choices=[*EPISODES, *projects, *quantum_projects, "science22", "qcs01", "qcs02", "qcs03", "idea01", "symmetry01", "idea02", "expression01", "aiwork01", "sgd01", "euler01", "eulerh01", "gausspi01", "godel01", "basis01", "qtier01", "lagrange01", "legendre01", "complex01", "samemath01", "samemath02", "samemath03", "cone01"])
    p.add_argument("--preview", action="store_true")
    a = p.parse_args()
    if a.episode in ("bloch01", "spin01", "density01", "jacobian01", "lens01", "inverse02"):
        command = [sys.executable, str(ROOT / EPISODES[a.episode][0])]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "softmax01":
        command = [sys.executable, str(ROOT / "episodes/softmax01_mathematical_world/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "score01":
        command = [sys.executable, str(ROOT / "episodes/score01_distribution_flow/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "shor01":
        command = [sys.executable, str(ROOT / "episodes/shor01_period_qft/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "transcendental01":
        command = [sys.executable, str(ROOT / "episodes/transcendental01_euler_pi/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "schrodmap01":
        command = [sys.executable, str(ROOT / "episodes/schrodmap01_mathematical_world/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "detsum01":
        command = [sys.executable, str(ROOT / "episodes/detsum01_birth_to_algorithm/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat22":
        command = [sys.executable, str(ROOT / "episodes/csat22_sequence_count/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat21":
        command = [sys.executable, str(ROOT / "episodes/csat21_largest_root/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat20":
        command = [sys.executable, str(ROOT / "episodes/csat20_exp_log_intersection/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat19":
        command = [sys.executable, str(ROOT / "episodes/csat19_tangent_intercept/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat18":
        command = [sys.executable, str(ROOT / "episodes/csat18_arithmetic_steps/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat17":
        command = [sys.executable, str(ROOT / "episodes/csat17_restore_function/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat16":
        command = [sys.executable, str(ROOT / "episodes/csat16_exponential_equation/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat15":
        command = [sys.executable, str(ROOT / "episodes/csat15_absolute_cubic/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat14":
        command = [sys.executable, str(ROOT / "episodes/csat14_cosine_roots/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat13":
        command = [sys.executable, str(ROOT / "episodes/csat13_area_derivative/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat12":
        command = [sys.executable, str(ROOT / "episodes/csat12_geometric_ratio/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat11":
        command = [sys.executable, str(ROOT / "episodes/csat11_limit_linear/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat10":
        command = [sys.executable, str(ROOT / "episodes/csat10_log_substitution/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat09":
        command = [sys.executable, str(ROOT / "episodes/csat09_velocity_position/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat08":
        command = [sys.executable, str(ROOT / "episodes/csat08_cosine_law/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat07":
        command = [sys.executable, str(ROOT / "episodes/csat07_cubic_extrema/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat06":
        command = [sys.executable, str(ROOT / "episodes/csat06_trig_sign/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat05":
        command = [sys.executable, str(ROOT / "episodes/csat05_product_rule/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat04":
        command = [sys.executable, str(ROOT / "episodes/csat04_one_sided_limits/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat03":
        command = [sys.executable, str(ROOT / "episodes/csat03_sigma/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat02":
        command = [sys.executable, str(ROOT / "episodes/csat02_derivative/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "csat01":
        command = [sys.executable, str(ROOT / "episodes/csat01_exponent/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "cone01":
        command = [sys.executable, str(ROOT / "episodes/cone01_conic_orbits/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "eulerh01":
        command = [sys.executable, str(ROOT / "episodes/euler01_homology/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "discriminant01":
        command = [sys.executable, str(ROOT / "episodes/discriminant01_geometry/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "newton01":
        command = [sys.executable, str(ROOT / "episodes/newton01_local_linear/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "lhopital01":
        command = [sys.executable, str(ROOT / "episodes/lhopital01_relative_change/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "gausspi01":
        command = [sys.executable, str(ROOT / "episodes/gausspi01_normalization/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "samemath03":
        command = [sys.executable, str(ROOT / "episodes/samemath03_pca/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "samemath02":
        command = [sys.executable, str(ROOT / "episodes/samemath02_heat_brownian/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "samemath01":
        command = [sys.executable, str(ROOT / "episodes/samemath01_least_squares/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "benford01":
        command = [sys.executable, str(ROOT / "episodes/benford01_log_intervals/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "square01":
        command = [sys.executable, str(ROOT / "episodes/square01_area_derivative/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "energy01":
        command = [sys.executable, str(ROOT / "episodes/energy01_force_gradient/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "harmonic01":
        command = [sys.executable, str(ROOT / "episodes/harmonic01_small_oscillations/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "taylor01":
        command = [sys.executable, str(ROOT / "episodes/taylor01_local_geometry/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "conv01":
        command = [sys.executable, str(ROOT / "episodes/conv01_fourier_basis/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "egeom01":
        command = [sys.executable, str(ROOT / "episodes/egeom01_area_inverse/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "log01":
        command = [sys.executable, str(ROOT / "episodes/log01_ratio_area/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "trig01":
        command = [sys.executable, str(ROOT / "episodes/trig01_rotation_addition/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "complex02":
        command = [sys.executable, str(ROOT / "episodes/complex02_holomorphic/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "complex01":
        command = [sys.executable, str(ROOT / "episodes/complex01_rotation_derivative/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "legendre01":
        command = [sys.executable, str(ROOT / "episodes/legendre01_tangent_duality/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "lagrange01":
        command = [sys.executable, str(ROOT / "episodes/lagrange01_constraint_value/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "qtier01":
        command = [sys.executable, str(ROOT / "episodes/qtier01_experiments/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "basis01":
        command = [sys.executable, str(ROOT / "episodes/basis01_fourier_heat/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "godel01":
        command = [sys.executable, str(ROOT / "episodes/godel01_proof_limits/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "euler01":
        command = [sys.executable, str(ROOT / "episodes/euler01_rotation_waves/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "sgd01":
        command = [sys.executable, str(ROOT / "episodes/sgd01_sampling_noise/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "aiwork01":
        command = [sys.executable, str(ROOT / "episodes/aiwork01_training_inference/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "expression01":
        command = [sys.executable, str(ROOT / "episodes/expression01_sentence_meaning/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "idea02":
        command = [sys.executable, str(ROOT / "episodes/idea02_language_thought/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "quotient01":
        command = [sys.executable, str(ROOT / "episodes/quotient01_grouping/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "commute01":
        command = [sys.executable, str(ROOT / "episodes/commute01_rotation/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "invariant01":
        command = [sys.executable, str(ROOT / "episodes/invariant01_fifteen/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "fft01":
        command = [sys.executable, str(ROOT / "episodes/fft01_butterfly/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode in {"deteff01", "gamma01"}:
        scene_path, _ = EPISODES[a.episode]
        command = [sys.executable, str((ROOT / scene_path).with_name("build.py"))]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "detperm01":
        command = [sys.executable, str(ROOT / "episodes/detperm01_permutation_sign/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "detgeom01":
        command = [sys.executable, str(ROOT / "episodes/detgeom01_area_orientation/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "euclid01":
        command = [sys.executable, str(ROOT / "episodes/euclid01_invariant_complexity/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "analysisdyn01":
        command = [sys.executable, str(ROOT / "episodes/analysisdyn01_change_to_behavior/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "probmodel01":
        command = [sys.executable, str(ROOT / "episodes/probmodel01_collective_behavior/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "fermat01":
        command = [sys.executable, str(ROOT / "episodes/fermat01_modularity/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "mathlang01":
        command = [sys.executable, str(ROOT / "episodes/mathlang01_formal_language/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "perspective01":
        command = [sys.executable, str(ROOT / "episodes/perspective01_analysis_algebra/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "fta01":
        command = [sys.executable, str(ROOT / "episodes/fta01_complex_roots/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "galois01":
        command = [sys.executable, str(ROOT / "episodes/galois01_quintic/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "symmetry01":
        command = [sys.executable, str(ROOT / "episodes/symmetry01_group/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "idea01":
        command = [sys.executable, str(ROOT / "episodes/idea01_common_structure/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "qcs03":
        command = [sys.executable, str(ROOT / "longforms/qcs03_random/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "qcs02":
        command = [sys.executable, str(ROOT / "longforms/qcs02_structure/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "qcs01":
        command = [sys.executable, str(ROOT / "longforms/qcs01_speed/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "circle01":
        command = [sys.executable, str(ROOT / "episodes/circle01_shared_dynamics/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "riemann01":
        command = [sys.executable, str(ROOT / "episodes/riemann01_prime_waves/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "coprime01":
        command = [sys.executable, str(ROOT / "episodes/coprime01_visible_lattice/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "normal01":
        command = [sys.executable, str(ROOT / "episodes/normal01_pi_statistics/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "delta01":
        command = [sys.executable, str(ROOT / "episodes/delta01_infinity_compression/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "pi01":
        command = [sys.executable, str(ROOT / "episodes/pi01_bbp/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "mod01":
        command = [sys.executable, str(ROOT / "episodes/mod01_residue_arithmetic/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "padic01":
        command = [sys.executable, str(ROOT / "episodes/padic01_local_global/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "freivalds01":
        command = [sys.executable, str(ROOT / "episodes/freivalds01_random_verification/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "bernoulli01":
        command = [sys.executable, str(ROOT / "episodes/bernoulli01_estimation/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "irrational01":
        command = [sys.executable, str(ROOT / "episodes/irrational01_boundaries/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "genfunc02":
        command = [sys.executable, str(ROOT / "episodes/genfunc02_catalan/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "genfunc01":
        command = [sys.executable, str(ROOT / "episodes/genfunc01_dice/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "science22":
        command = [sys.executable, str(ROOT / "episodes/science22_compton/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode in quantum_projects:
        quantum_project, quantum_layout = quantum_projects[a.episode]
        command = [sys.executable, str(ROOT / "quantum_series" / "episodes" / quantum_project / "build.py"),
                   "--layout", quantum_layout]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode in projects:
        project, layout = projects[a.episode]
        command = [sys.executable, str(ROOT / "longforms" / project / "build.py"), "--layout", layout]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "corr01":
        command = [sys.executable, str(ROOT / "episodes/corr01_angle/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "variance01":
        command = [sys.executable, str(ROOT / "episodes/variance01_lost_dimension/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "pca01":
        command = [sys.executable, str(ROOT / "episodes/pca01_covariance_noise/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "ssm01":
        command = [sys.executable, str(ROOT / "episodes/ssm01_matrix_memory/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "hopfield02":
        command = [sys.executable, str(ROOT / "episodes/hopfield02_attention/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "poincare01":
        command = [sys.executable, str(ROOT / "episodes/poincare01_hierarchy/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "rope01":
        command = [sys.executable, str(ROOT / "episodes/rope01_complex_rotation/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "euler02":
        command = [sys.executable, str(ROOT / "episodes/euler02_power_balance/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "projective01":
        command = [sys.executable, str(ROOT / "episodes/projective01_infinity_line/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "born01":
        command = [sys.executable, str(ROOT / "episodes/born01_projection_probability/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "inner01":
        command = [sys.executable, str(ROOT / "episodes/inner01_function_orthogonality/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    if a.episode == "wigner01":
        command = [sys.executable, str(ROOT / "episodes/wigner01_semicircle/build.py")]
        if a.preview: command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    source, scene = EPISODES[a.episode]
<<<<<<< HEAD
    if a.episode in ("tensor01r", "tensor02", "tensor03", "tau01", "quantum14", "quantum15", "flip01", "inverse01", "vote01", "bhinfo01", "complexflow02", "antman01", "turing01", "bloom01", "koopman01"):
=======
<<<<<<< HEAD
    if a.episode in ("tensor01r", "tensor02", "tensor03", "tau01", "quantum14", "quantum15", "flip01", "inverse01", "vote01", "bhinfo01", "complexflow02", "turing01", "blackhole01"):
=======
<<<<<<< HEAD
    if a.episode in ("tensor01r", "tensor02", "tensor03", "tau01", "quantum14", "quantum15", "flip01", "inverse01", "vote01", "bhinfo01", "complexflow02", "antman01"):
=======
    if a.episode in ("tensor01r", "tensor02", "tensor03", "tau01", "quantum14", "quantum15", "flip01", "inverse01", "vote01", "bhinfo01", "complexflow02", "turing01"):
>>>>>>> e85e0767a107f9147a078335249ca755153a28cd
>>>>>>> 6ea0fcf3aec960d39d28623cea00749415914df3
>>>>>>> 01b9569417beb703fca341b5d72dff3754517016
        subprocess.run([sys.executable, source] + (["--preview"] if a.preview else []),cwd=ROOT,check=True)
        return
    if a.episode == "unity01":
        command = [sys.executable, str(ROOT / "episodes/unity01_roots/build.py")]
        if a.preview:
            command.append("--preview")
        subprocess.run(command, cwd=ROOT, check=True)
        return
    env = os.environ.copy()
    if a.episode in ("solitary01", "golden01", "complexflow01", "diffusion01"):
        tex_bin = ROOT / ".tools/TinyTeX/TinyTeX/bin/windows"
        if tex_bin.is_dir():
            env["PATH"] = str(tex_bin) + os.pathsep + env.get("PATH", "")
    if a.episode == "reggeom01v":
        env.update(VIDEO_LAYOUT="portrait")
    if a.episode in ("nncalc01", "nncalc02", "nncalc03", "nncalc04", "nncalc05", "nncalc06", "nncalc07", "nncalc08", "reggeom01"):
        env.update(VIDEO_WIDTH="640" if a.preview else "1920", VIDEO_HEIGHT="360" if a.preview else "1080")
    else:
        env.update(VIDEO_WIDTH="360" if a.preview else "1080", VIDEO_HEIGHT="640" if a.preview else "1920")
    media = ROOT / "media" / a.episode / ("preview" if a.preview else "final")
    subprocess.run([sys.executable, "-m", "manim", "render", source, scene, "--media_dir", str(media)], cwd=ROOT, env=env, check=True)
    latest = max((media / "videos").rglob(scene + ".mp4"), key=lambda p: p.stat().st_mtime)
    output = ROOT / "exports" / (a.episode + ("_preview" if a.preview else "") + ".mp4")
    output.parent.mkdir(exist_ok=True)
    if a.episode == "tensor01":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(latest), "-c", "copy",
                        "-bsf:v", "setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512:duration=512",
                        "-movflags", "+faststart", str(output)], check=True)
        print("Export:", output)
        return
    if a.episode == "sqrt01":
        finish = (ROOT / source).with_name("finish.py")
        command = [sys.executable, str(finish), str(latest), str(output)]
        if env.get("SQRT01_CORE_PREVIEW") == "1":
            command.append("--core-preview")
        subprocess.run(command, cwd=ROOT, check=True)
    elif a.episode == "ecc01":
        # Reset Manim's concatenated timestamps without re-encoding the video.
        import av
        from fractions import Fraction

        with av.open(str(latest)) as source_video:
            source_stream = source_video.streams.video[0]
            packets = [packet for packet in source_video.demux(source_stream) if packet.dts is not None]
            presentation_order = {pts: index for index, pts in
                                  enumerate(sorted(packet.pts for packet in packets))}
            if len(packets) != 5310 or len(presentation_order) != len(packets):
                raise RuntimeError("Expected 5310 frames with distinct presentation timestamps")
            decode_delay = round(-packets[0].dts * source_stream.time_base * 30)
            with av.open(str(output), "w", options={"movflags": "+faststart"}) as target:
                video = target.add_stream_from_template(source_stream)
                for index, packet in enumerate(packets):
                    packet.pts = presentation_order[packet.pts]
                    packet.dts = index - decode_delay
                    packet.duration = 1
                    packet.time_base = Fraction(1, 30)
                    packet.stream = video
                    target.mux(packet)
    else:
        shutil.copy2(latest, output)
    if a.episode in ("mult01", "reggeom01", "reggeom01v"):
        # Manim's partial-clip concatenation can introduce millisecond PTS drift.
        # Assign each frame its exact 30fps presentation timestamp.
        normalized = output.with_name(output.stem + "_cfr.mp4")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(output),
                        "-vf", "setpts=N/(30*TB)", "-r", "30", "-fps_mode", "cfr",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-an", "-movflags", "+faststart", str(normalized)], check=True)
        normalized.replace(output)
    print(f"Export: {output}")
if __name__ == "__main__":
    main()
