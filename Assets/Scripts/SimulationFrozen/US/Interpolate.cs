using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class Interpolate : MonoBehaviour
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024NewEase_00241756 : GenericGenerator<Vector3>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Vector3>, IEnumerator
		{
			internal Vector3 _0024distance_00241757;

			internal object _0024i_00241758;

			internal IEnumerator _0024_0024iterator_0024181_00241759;

			internal ICallable _0024ease_00241760;

			internal Vector3 _0024start_00241761;

			internal Vector3 _0024end_00241762;

			internal float _0024total_00241763;

			internal IEnumerator _0024driver_00241764;

			public _0024(ICallable ease, Vector3 start, Vector3 end, float total, IEnumerator driver)
			{
				_0024ease_00241760 = ease;
				_0024start_00241761 = start;
				_0024end_00241762 = end;
				_0024total_00241763 = total;
				_0024driver_00241764 = driver;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024distance_00241757 = _0024end_00241762 - _0024start_00241761;
					_0024_0024iterator_0024181_00241759 = UnityRuntimeServices.GetEnumerator(_0024driver_00241764);
					goto case 2;
				case 2:
					if (_0024_0024iterator_0024181_00241759.MoveNext())
					{
						_0024i_00241758 = _0024_0024iterator_0024181_00241759.Current;
						result = (Yield(2, Ease(_0024ease_00241760, _0024start_00241761, _0024distance_00241757, RuntimeServices.UnboxSingle(_0024i_00241758), _0024total_00241763)) ? 1 : 0);
						break;
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal ICallable _0024ease_00241765;

		internal Vector3 _0024start_00241766;

		internal Vector3 _0024end_00241767;

		internal float _0024total_00241768;

		internal IEnumerator _0024driver_00241769;

		public _0024NewEase_00241756(ICallable ease, Vector3 start, Vector3 end, float total, IEnumerator driver)
		{
			_0024ease_00241765 = ease;
			_0024start_00241766 = start;
			_0024end_00241767 = end;
			_0024total_00241768 = total;
			_0024driver_00241769 = driver;
		}

		public override IEnumerator<Vector3> GetEnumerator()
		{
			return new _0024(_0024ease_00241765, _0024start_00241766, _0024end_00241767, _0024total_00241768, _0024driver_00241769);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024NewBezier_00241770 : GenericGenerator<Vector3>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Vector3>, IEnumerator
		{
			internal Vector3[] _0024points_00241771;

			internal object _0024step_00241772;

			internal int _0024i_00241773;

			internal IEnumerator _0024_0024iterator_0024182_00241774;

			internal ICallable _0024ease_00241775;

			internal IList _0024nodes_00241776;

			internal ICallable _0024toVector3_00241777;

			internal float _0024maxStep_00241778;

			internal IEnumerator _0024steps_00241779;

			public _0024(ICallable ease, IList nodes, ICallable toVector3, float maxStep, IEnumerator steps)
			{
				_0024ease_00241775 = ease;
				_0024nodes_00241776 = nodes;
				_0024toVector3_00241777 = toVector3;
				_0024maxStep_00241778 = maxStep;
				_0024steps_00241779 = steps;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024nodes_00241776.Count >= 2)
					{
						_0024points_00241771 = new Vector3[_0024nodes_00241776.Count];
						_0024_0024iterator_0024182_00241774 = UnityRuntimeServices.GetEnumerator(_0024steps_00241779);
						goto case 2;
					}
					goto IL_0118;
				case 2:
					if (_0024_0024iterator_0024182_00241774.MoveNext())
					{
						_0024step_00241772 = _0024_0024iterator_0024182_00241774.Current;
						for (_0024i_00241773 = 0; _0024i_00241773 < _0024nodes_00241776.Count; _0024i_00241773++)
						{
							ref Vector3 reference = ref _0024points_00241771[_0024i_00241773];
							reference = (Vector3)_0024toVector3_00241777.Call(new object[1] { _0024nodes_00241776[_0024i_00241773] });
						}
						result = (Yield(2, Bezier(_0024ease_00241775, _0024points_00241771, RuntimeServices.UnboxSingle(_0024step_00241772), _0024maxStep_00241778)) ? 1 : 0);
						break;
					}
					goto IL_0118;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0118:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal ICallable _0024ease_00241780;

		internal IList _0024nodes_00241781;

		internal ICallable _0024toVector3_00241782;

		internal float _0024maxStep_00241783;

		internal IEnumerator _0024steps_00241784;

		public _0024NewBezier_00241770(ICallable ease, IList nodes, ICallable toVector3, float maxStep, IEnumerator steps)
		{
			_0024ease_00241780 = ease;
			_0024nodes_00241781 = nodes;
			_0024toVector3_00241782 = toVector3;
			_0024maxStep_00241783 = maxStep;
			_0024steps_00241784 = steps;
		}

		public override IEnumerator<Vector3> GetEnumerator()
		{
			return new _0024(_0024ease_00241780, _0024nodes_00241781, _0024toVector3_00241782, _0024maxStep_00241783, _0024steps_00241784);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024NewCatmullRom_00241785 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal int _0024last_00241786;

			internal int _0024current_00241787;

			internal int _0024previous_00241788;

			internal int _0024start_00241789;

			internal int _0024end_00241790;

			internal int _0024next_00241791;

			internal int _0024stepCount_00241792;

			internal int _0024step_00241793;

			internal IList _0024nodes_00241794;

			internal ICallable _0024toVector3_00241795;

			internal int _0024slices_00241796;

			internal bool _0024loop_00241797;

			public _0024(IList nodes, ICallable toVector3, int slices, bool loop)
			{
				_0024nodes_00241794 = nodes;
				_0024toVector3_00241795 = toVector3;
				_0024slices_00241796 = slices;
				_0024loop_00241797 = loop;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024nodes_00241794.Count >= 2)
					{
						result = (Yield(2, _0024toVector3_00241795.Call(new object[1] { _0024nodes_00241794[0] })) ? 1 : 0);
						break;
					}
					goto IL_0299;
				case 2:
					_0024last_00241786 = _0024nodes_00241794.Count - 1;
					_0024current_00241787 = 0;
					goto IL_027d;
				case 3:
					_0024step_00241793++;
					goto IL_025e;
				case 1:
					{
						result = 0;
						break;
					}
					IL_027d:
					if (_0024loop_00241797 || _0024current_00241787 < _0024last_00241786)
					{
						if (_0024loop_00241797 && _0024current_00241787 > _0024last_00241786)
						{
							_0024current_00241787 = 0;
						}
						_0024previous_00241788 = ((_0024current_00241787 != 0) ? (_0024current_00241787 - 1) : ((!_0024loop_00241797) ? _0024current_00241787 : _0024last_00241786));
						_0024start_00241789 = _0024current_00241787;
						_0024end_00241790 = ((_0024current_00241787 != _0024last_00241786) ? (_0024current_00241787 + 1) : ((!_0024loop_00241797) ? _0024current_00241787 : 0));
						_0024next_00241791 = ((_0024end_00241790 != _0024last_00241786) ? (_0024end_00241790 + 1) : ((!_0024loop_00241797) ? _0024end_00241790 : 0));
						_0024stepCount_00241792 = _0024slices_00241796 + 1;
						_0024step_00241793 = 1;
						goto IL_025e;
					}
					goto IL_0299;
					IL_025e:
					if (_0024step_00241793 <= _0024stepCount_00241792)
					{
						result = (Yield(3, CatmullRom((Vector3)_0024toVector3_00241795.Call(new object[1] { _0024nodes_00241794[_0024previous_00241788] }), (Vector3)_0024toVector3_00241795.Call(new object[1] { _0024nodes_00241794[_0024start_00241789] }), (Vector3)_0024toVector3_00241795.Call(new object[1] { _0024nodes_00241794[_0024end_00241790] }), (Vector3)_0024toVector3_00241795.Call(new object[1] { _0024nodes_00241794[_0024next_00241791] }), _0024step_00241793, _0024stepCount_00241792)) ? 1 : 0);
						break;
					}
					_0024current_00241787++;
					goto IL_027d;
					IL_0299:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal IList _0024nodes_00241798;

		internal ICallable _0024toVector3_00241799;

		internal int _0024slices_00241800;

		internal bool _0024loop_00241801;

		public _0024NewCatmullRom_00241785(IList nodes, ICallable toVector3, int slices, bool loop)
		{
			_0024nodes_00241798 = nodes;
			_0024toVector3_00241799 = toVector3;
			_0024slices_00241800 = slices;
			_0024loop_00241801 = loop;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024nodes_00241798, _0024toVector3_00241799, _0024slices_00241800, _0024loop_00241801);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024NewTimer_00241802 : GenericGenerator<float>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<float>, IEnumerator
		{
			internal float _0024elapsedTime_00241803;

			internal float _0024duration_00241804;

			public _0024(float duration)
			{
				_0024duration_00241804 = duration;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024elapsedTime_00241803 = 0f;
					goto case 3;
				case 2:
					_0024elapsedTime_00241803 += Time.deltaTime;
					if (!(_0024elapsedTime_00241803 < _0024duration_00241804))
					{
						result = (Yield(3, _0024elapsedTime_00241803) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					if (_0024elapsedTime_00241803 < _0024duration_00241804)
					{
						result = (Yield(2, _0024elapsedTime_00241803) ? 1 : 0);
						break;
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024duration_00241805;

		public _0024NewTimer_00241802(float duration)
		{
			_0024duration_00241805 = duration;
		}

		public override IEnumerator<float> GetEnumerator()
		{
			return new _0024(_0024duration_00241805);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024NewCounter_00241806 : GenericGenerator<int>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<int>, IEnumerator
		{
			internal int _0024i_00241807;

			internal int _0024start_00241808;

			internal int _0024end_00241809;

			internal int _0024step_00241810;

			public _0024(int start, int end, int step)
			{
				_0024start_00241808 = start;
				_0024end_00241809 = end;
				_0024step_00241810 = step;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024i_00241807 = _0024start_00241808;
					goto IL_004d;
				case 2:
					_0024i_00241807 += _0024step_00241810;
					goto IL_004d;
				case 1:
					{
						result = 0;
						break;
					}
					IL_004d:
					if (_0024i_00241807 <= _0024end_00241809)
					{
						result = (Yield(2, _0024i_00241807) ? 1 : 0);
						break;
					}
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024start_00241811;

		internal int _0024end_00241812;

		internal int _0024step_00241813;

		public _0024NewCounter_00241806(int start, int end, int step)
		{
			_0024start_00241811 = start;
			_0024end_00241812 = end;
			_0024step_00241813 = step;
		}

		public override IEnumerator<int> GetEnumerator()
		{
			return new _0024(_0024start_00241811, _0024end_00241812, _0024step_00241813);
		}
	}

	public static IEnumerator NewEase(ICallable ease, Vector3 start, Vector3 end, float duration)
	{
		IEnumerator driver = NewTimer(duration);
		return NewEase(ease, start, end, duration, driver);
	}

	public static IEnumerator NewEase(ICallable ease, Vector3 start, Vector3 end, int slices)
	{
		IEnumerator driver = NewCounter(0, slices + 1, 1);
		return NewEase(ease, start, end, slices + 1, driver);
	}

	public static IEnumerator NewEase(ICallable ease, Vector3 start, Vector3 end, float total, IEnumerator driver)
	{
		return new _0024NewEase_00241756(ease, start, end, total, driver).GetEnumerator();
	}

	public static Vector3 Ease(ICallable ease, Vector3 start, Vector3 distance, float elapsedTime, float duration)
	{
		start.x = RuntimeServices.UnboxSingle(ease.Call(new object[4] { start.x, distance.x, elapsedTime, duration }));
		start.y = RuntimeServices.UnboxSingle(ease.Call(new object[4] { start.y, distance.y, elapsedTime, duration }));
		start.z = RuntimeServices.UnboxSingle(ease.Call(new object[4] { start.z, distance.z, elapsedTime, duration }));
		return start;
	}

	public static ICallable Ease(EaseType type)
	{
		ICallable result = null;
		switch (type)
		{
		case EaseType.Linear:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(Linear));
			break;
		case EaseType.EaseInQuad:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInQuad));
			break;
		case EaseType.EaseOutQuad:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutQuad));
			break;
		case EaseType.EaseInOutQuad:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutQuad));
			break;
		case EaseType.EaseInCubic:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInCubic));
			break;
		case EaseType.EaseOutCubic:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutCubic));
			break;
		case EaseType.EaseInOutCubic:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutCubic));
			break;
		case EaseType.EaseInQuart:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInQuart));
			break;
		case EaseType.EaseOutQuart:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutQuart));
			break;
		case EaseType.EaseInOutQuart:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutQuart));
			break;
		case EaseType.EaseInQuint:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInQuint));
			break;
		case EaseType.EaseOutQuint:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutQuint));
			break;
		case EaseType.EaseInOutQuint:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutQuint));
			break;
		case EaseType.EaseInSine:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInSine));
			break;
		case EaseType.EaseOutSine:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutSine));
			break;
		case EaseType.EaseInOutSine:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutSine));
			break;
		case EaseType.EaseInExpo:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInExpo));
			break;
		case EaseType.EaseOutExpo:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutExpo));
			break;
		case EaseType.EaseInOutExpo:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutExpo));
			break;
		case EaseType.EaseInCirc:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInCirc));
			break;
		case EaseType.EaseOutCirc:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseOutCirc));
			break;
		case EaseType.EaseInOutCirc:
			result = new FwwBooCallable(new __Interpolate_Ease_0024callable33_0024147_41__(EaseInOutCirc));
			break;
		}
		return result;
	}

	public static IEnumerator NewBezier(ICallable ease, Transform[] nodes, float duration)
	{
		IEnumerator steps = NewTimer(duration);
		return NewBezier(ease, nodes, new FwwBooCallable(new __Interpolate_NewBezier_0024callable34_0024186_33__(TransformDotPosition)), duration, steps);
	}

	public static IEnumerator NewBezier(ICallable ease, Transform[] nodes, int slices)
	{
		IEnumerator steps = NewCounter(0, slices + 1, 1);
		return NewBezier(ease, nodes, new FwwBooCallable(new __Interpolate_NewBezier_0024callable34_0024186_33__(TransformDotPosition)), slices + 1, steps);
	}

	public static IEnumerator NewBezier(ICallable ease, Vector3[] points, float duration)
	{
		IEnumerator steps = NewTimer(duration);
		return NewBezier(ease, points, new FwwBooCallable(new __Interpolate_NewBezier_0024callable35_0024206_34__(Identity)), duration, steps);
	}

	public static IEnumerator NewBezier(ICallable ease, Vector3[] points, int slices)
	{
		IEnumerator steps = NewCounter(0, slices + 1, 1);
		return NewBezier(ease, points, new FwwBooCallable(new __Interpolate_NewBezier_0024callable35_0024206_34__(Identity)), slices + 1, steps);
	}

	public static IEnumerator NewBezier(ICallable ease, IList nodes, ICallable toVector3, float maxStep, IEnumerator steps)
	{
		return new _0024NewBezier_00241770(ease, nodes, toVector3, maxStep, steps).GetEnumerator();
	}

	public static Vector3 Bezier(ICallable ease, Vector3[] points, float elapsedTime, float duration)
	{
		for (int num = UnityScript.Lang.Extensions.get_length((System.Array)points) - 1; num > 0; num--)
		{
			for (int i = 0; i < num; i++)
			{
				points[i].x = RuntimeServices.UnboxSingle(ease.Call(new object[4]
				{
					points[i].x,
					points[i + 1].x - points[i].x,
					elapsedTime,
					duration
				}));
				points[i].y = RuntimeServices.UnboxSingle(ease.Call(new object[4]
				{
					points[i].y,
					points[i + 1].y - points[i].y,
					elapsedTime,
					duration
				}));
				points[i].z = RuntimeServices.UnboxSingle(ease.Call(new object[4]
				{
					points[i].z,
					points[i + 1].z - points[i].z,
					elapsedTime,
					duration
				}));
			}
		}
		return points[0];
	}

	public static IEnumerator NewCatmullRom(Transform[] nodes, int slices, bool loop)
	{
		return NewCatmullRom(nodes, new FwwBooCallable(new __Interpolate_NewBezier_0024callable34_0024186_33__(TransformDotPosition)), slices, loop);
	}

	public static IEnumerator NewCatmullRom(Vector3[] points, int slices, bool loop)
	{
		return NewCatmullRom(points, new FwwBooCallable(new __Interpolate_NewBezier_0024callable35_0024206_34__(Identity)), slices, loop);
	}

	public static IEnumerator NewCatmullRom(IList nodes, ICallable toVector3, int slices, bool loop)
	{
		return new _0024NewCatmullRom_00241785(nodes, toVector3, slices, loop).GetEnumerator();
	}

	public static Vector3 CatmullRom(Vector3 previous, Vector3 start, Vector3 end, Vector3 next, float elapsedTime, float duration)
	{
		float num = elapsedTime / duration;
		float num2 = num * num;
		float num3 = num2 * num;
		return previous * (-0.5f * num3 + num2 - 0.5f * num) + start * (1.5f * num3 + -2.5f * num2 + 1f) + end * (-1.5f * num3 + 2f * num2 + 0.5f * num) + next * (0.5f * num3 - 0.5f * num2);
	}

	public static IEnumerator NewTimer(float duration)
	{
		return new _0024NewTimer_00241802(duration).GetEnumerator();
	}

	public static IEnumerator NewCounter(int start, int end, int step)
	{
		return new _0024NewCounter_00241806(start, end, step).GetEnumerator();
	}

	public static Vector3 Identity(Vector3 v)
	{
		return v;
	}

	public static Vector3 TransformDotPosition(Transform t)
	{
		return t.position;
	}

	public static float Linear(float start, float distance, float elapsedTime, float duration)
	{
		if (!(elapsedTime <= duration))
		{
			elapsedTime = duration;
		}
		return distance * (elapsedTime / duration) + start;
	}

	public static float EaseInQuad(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		return distance * elapsedTime * elapsedTime + start;
	}

	public static float EaseOutQuad(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		return (0f - distance) * elapsedTime * (elapsedTime - 2f) + start;
	}

	public static float EaseInOutQuad(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / (duration / 2f)) : 2f);
		float result;
		if (!(elapsedTime >= 1f))
		{
			result = distance / 2f * elapsedTime * elapsedTime + start;
		}
		else
		{
			elapsedTime -= 1f;
			result = (0f - distance) / 2f * (elapsedTime * (elapsedTime - 2f) - 1f) + start;
		}
		return result;
	}

	public static float EaseInCubic(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		return distance * elapsedTime * elapsedTime * elapsedTime + start;
	}

	public static float EaseOutCubic(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		elapsedTime -= 1f;
		return distance * (elapsedTime * elapsedTime * elapsedTime + 1f) + start;
	}

	public static float EaseInOutCubic(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / (duration / 2f)) : 2f);
		float result;
		if (!(elapsedTime >= 1f))
		{
			result = distance / 2f * elapsedTime * elapsedTime * elapsedTime + start;
		}
		else
		{
			elapsedTime -= 2f;
			result = distance / 2f * (elapsedTime * elapsedTime * elapsedTime + 2f) + start;
		}
		return result;
	}

	public static float EaseInQuart(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		return distance * elapsedTime * elapsedTime * elapsedTime * elapsedTime + start;
	}

	public static float EaseOutQuart(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		elapsedTime -= 1f;
		return (0f - distance) * (elapsedTime * elapsedTime * elapsedTime * elapsedTime - 1f) + start;
	}

	public static float EaseInOutQuart(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / (duration / 2f)) : 2f);
		float result;
		if (!(elapsedTime >= 1f))
		{
			result = distance / 2f * elapsedTime * elapsedTime * elapsedTime * elapsedTime + start;
		}
		else
		{
			elapsedTime -= 2f;
			result = (0f - distance) / 2f * (elapsedTime * elapsedTime * elapsedTime * elapsedTime - 2f) + start;
		}
		return result;
	}

	public static float EaseInQuint(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		return distance * elapsedTime * elapsedTime * elapsedTime * elapsedTime * elapsedTime + start;
	}

	public static float EaseOutQuint(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		elapsedTime -= 1f;
		return distance * (elapsedTime * elapsedTime * elapsedTime * elapsedTime * elapsedTime + 1f) + start;
	}

	public static float EaseInOutQuint(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / (duration / 2f)) : 2f);
		float result;
		if (!(elapsedTime >= 1f))
		{
			result = distance / 2f * elapsedTime * elapsedTime * elapsedTime * elapsedTime * elapsedTime + start;
		}
		else
		{
			elapsedTime -= 2f;
			result = distance / 2f * (elapsedTime * elapsedTime * elapsedTime * elapsedTime * elapsedTime + 2f) + start;
		}
		return result;
	}

	public static float EaseInSine(float start, float distance, float elapsedTime, float duration)
	{
		if (!(elapsedTime <= duration))
		{
			elapsedTime = duration;
		}
		return (0f - distance) * Mathf.Cos(elapsedTime / duration * ((float)System.Math.PI / 2f)) + distance + start;
	}

	public static float EaseOutSine(float start, float distance, float elapsedTime, float duration)
	{
		if (!(elapsedTime <= duration))
		{
			elapsedTime = duration;
		}
		return distance * Mathf.Sin(elapsedTime / duration * ((float)System.Math.PI / 2f)) + start;
	}

	public static float EaseInOutSine(float start, float distance, float elapsedTime, float duration)
	{
		if (!(elapsedTime <= duration))
		{
			elapsedTime = duration;
		}
		return (0f - distance) / 2f * (Mathf.Cos((float)System.Math.PI * elapsedTime / duration) - 1f) + start;
	}

	public static float EaseInExpo(float start, float distance, float elapsedTime, float duration)
	{
		if (!(elapsedTime <= duration))
		{
			elapsedTime = duration;
		}
		return distance * Mathf.Pow(2f, 10f * (elapsedTime / duration - 1f)) + start;
	}

	public static float EaseOutExpo(float start, float distance, float elapsedTime, float duration)
	{
		if (!(elapsedTime <= duration))
		{
			elapsedTime = duration;
		}
		return distance * (0f - Mathf.Pow(2f, -10f * elapsedTime / duration) + 1f) + start;
	}

	public static float EaseInOutExpo(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / (duration / 2f)) : 2f);
		float result;
		if (!(elapsedTime >= 1f))
		{
			result = distance / 2f * Mathf.Pow(2f, 10f * (elapsedTime - 1f)) + start;
		}
		else
		{
			elapsedTime -= 1f;
			result = distance / 2f * (0f - Mathf.Pow(2f, -10f * elapsedTime) + 2f) + start;
		}
		return result;
	}

	public static float EaseInCirc(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		return (0f - distance) * (Mathf.Sqrt(1f - elapsedTime * elapsedTime) - 1f) + start;
	}

	public static float EaseOutCirc(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / duration) : 1f);
		elapsedTime -= 1f;
		return distance * Mathf.Sqrt(1f - elapsedTime * elapsedTime) + start;
	}

	public static float EaseInOutCirc(float start, float distance, float elapsedTime, float duration)
	{
		elapsedTime = ((elapsedTime <= duration) ? (elapsedTime / (duration / 2f)) : 2f);
		float result;
		if (!(elapsedTime >= 1f))
		{
			result = (0f - distance) / 2f * (Mathf.Sqrt(1f - elapsedTime * elapsedTime) - 1f) + start;
		}
		else
		{
			elapsedTime -= 2f;
			result = distance / 2f * (Mathf.Sqrt(1f - elapsedTime * elapsedTime) + 1f) + start;
		}
		return result;
	}

	public virtual void Main()
	{
	}
}
