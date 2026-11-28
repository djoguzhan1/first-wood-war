using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class CameraEffect : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024play_00242098 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00242099;

			internal GrayscaleSaturationEffect _0024gEff_00242100;

			internal Vignetting _0024vEff_00242101;

			internal CameraEffectList _0024effect_00242102;

			internal float _0024duration_00242103;

			internal float _0024from_00242104;

			internal float _0024to_00242105;

			internal CameraEffect _0024self__00242106;

			public _0024(CameraEffectList effect, float duration, float from, float to, CameraEffect self_)
			{
				_0024effect_00242102 = effect;
				_0024duration_00242103 = duration;
				_0024from_00242104 = from;
				_0024to_00242105 = to;
				_0024self__00242106 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024timer_00242099 = 0f;
					if (_0024effect_00242102 == CameraEffectList.SmoothGrayscale)
					{
						_0024gEff_00242100 = ((GrayscaleSaturationEffect)_0024self__00242106.GetComponent(typeof(GrayscaleSaturationEffect))) as GrayscaleSaturationEffect;
						if (_0024gEff_00242100 != null)
						{
							if (_0024to_00242105 == 0f)
							{
								_0024gEff_00242100.enabled = true;
							}
							_0024timer_00242099 = 0f;
							goto case 2;
						}
					}
					goto IL_0106;
				case 2:
					if (_0024timer_00242099 < 1f)
					{
						_0024timer_00242099 += 0.1f / _0024duration_00242103;
						_0024gEff_00242100.saturation = Mathf.Lerp(_0024from_00242104, _0024to_00242105, _0024timer_00242099);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					if (!(_0024to_00242105 <= 0f) && Device.isSlow())
					{
						_0024gEff_00242100.enabled = false;
					}
					goto IL_0106;
				case 3:
					if (_0024timer_00242099 < 1f)
					{
						_0024timer_00242099 += 0.1f / _0024duration_00242103;
						_0024vEff_00242101.intensity = Mathf.Lerp(_0024from_00242104, _0024to_00242105, _0024timer_00242099);
						result = (YieldDefault(3) ? 1 : 0);
						break;
					}
					if (_0024to_00242105 == 0f)
					{
						_0024vEff_00242101.enabled = false;
					}
					goto IL_01de;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0106:
					if (_0024effect_00242102 == CameraEffectList.Vignetting)
					{
						_0024vEff_00242101 = ((Vignetting)_0024self__00242106.GetComponent(typeof(Vignetting))) as Vignetting;
						if (_0024vEff_00242101 != null)
						{
							if (!(_0024to_00242105 <= 0f))
							{
								_0024vEff_00242101.enabled = false;
							}
							_0024timer_00242099 = 0f;
							goto case 3;
						}
					}
					goto IL_01de;
					IL_01de:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal CameraEffectList _0024effect_00242107;

		internal float _0024duration_00242108;

		internal float _0024from_00242109;

		internal float _0024to_00242110;

		internal CameraEffect _0024self__00242111;

		public _0024play_00242098(CameraEffectList effect, float duration, float from, float to, CameraEffect self_)
		{
			_0024effect_00242107 = effect;
			_0024duration_00242108 = duration;
			_0024from_00242109 = from;
			_0024to_00242110 = to;
			_0024self__00242111 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024effect_00242107, _0024duration_00242108, _0024from_00242109, _0024to_00242110, _0024self__00242111);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024play_00242112 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal Transform _0024tr_00242113;

			internal CameraEffectList _0024effect_00242114;

			internal CameraEffect _0024self__00242115;

			public _0024(Transform tr, CameraEffectList effect, CameraEffect self_)
			{
				_0024tr_00242113 = tr;
				_0024effect_00242114 = effect;
				_0024self__00242115 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00242115.StartCoroutine_Auto(_0024self__00242115.play(_0024tr_00242113, _0024effect_00242114, CameraEffectStartEnd.StartEnd))) ? 1 : 0);
					break;
				case 2:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024tr_00242116;

		internal CameraEffectList _0024effect_00242117;

		internal CameraEffect _0024self__00242118;

		public _0024play_00242112(Transform tr, CameraEffectList effect, CameraEffect self_)
		{
			_0024tr_00242116 = tr;
			_0024effect_00242117 = effect;
			_0024self__00242118 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024tr_00242116, _0024effect_00242117, _0024self__00242118);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024play_00242119 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal Transform _0024tr_00242120;

			internal CameraEffectList _0024effect_00242121;

			internal CameraEffectStartEnd _0024startEndState_00242122;

			internal CameraEffect _0024self__00242123;

			public _0024(Transform tr, CameraEffectList effect, CameraEffectStartEnd startEndState, CameraEffect self_)
			{
				_0024tr_00242120 = tr;
				_0024effect_00242121 = effect;
				_0024startEndState_00242122 = startEndState;
				_0024self__00242123 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (current.state != CameraEffectState.Idle || !current.counter(_0024effect_00242121))
					{
						goto case 1;
					}
					currentEffect = _0024effect_00242121;
					current.state = CameraEffectState.InProgress;
					_0024self__00242123.save();
					if (_0024startEndState_00242122 == CameraEffectStartEnd.StartOnly || _0024startEndState_00242122 == CameraEffectStartEnd.StartEnd || _0024startEndState_00242122 == CameraEffectStartEnd.NoLoad)
					{
						result = (Yield(2, _0024self__00242123.StartCoroutine_Auto(_0024self__00242123.start(_0024tr_00242120))) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					current.state = CameraEffectState.Started;
					result = (Yield(3, _0024self__00242123.StartCoroutine_Auto(_0024self__00242123.doEffect(_0024tr_00242120, _0024effect_00242121))) ? 1 : 0);
					break;
				case 3:
					result = (Yield(4, _0024self__00242123.StartCoroutine_Auto(_0024self__00242123.stopEffect(_0024tr_00242120, _0024effect_00242121))) ? 1 : 0);
					break;
				case 4:
					_0024self__00242123.transform.parent = _0024self__00242123.realParent;
					current.state = CameraEffectState.Ended;
					if (_0024startEndState_00242122 != CameraEffectStartEnd.NoLoad && (_0024startEndState_00242122 == CameraEffectStartEnd.EndOnly || _0024startEndState_00242122 == CameraEffectStartEnd.StartEnd))
					{
						result = (Yield(5, _0024self__00242123.StartCoroutine_Auto(_0024self__00242123.end())) ? 1 : 0);
						break;
					}
					goto case 5;
				case 5:
					if (_0024startEndState_00242122 != CameraEffectStartEnd.NoLoad)
					{
						_0024self__00242123.load();
					}
					current.state = CameraEffectState.EndAll;
					result = (YieldDefault(6) ? 1 : 0);
					break;
				case 6:
					current.state = CameraEffectState.Idle;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024tr_00242124;

		internal CameraEffectList _0024effect_00242125;

		internal CameraEffectStartEnd _0024startEndState_00242126;

		internal CameraEffect _0024self__00242127;

		public _0024play_00242119(Transform tr, CameraEffectList effect, CameraEffectStartEnd startEndState, CameraEffect self_)
		{
			_0024tr_00242124 = tr;
			_0024effect_00242125 = effect;
			_0024startEndState_00242126 = startEndState;
			_0024self__00242127 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024tr_00242124, _0024effect_00242125, _0024startEndState_00242126, _0024self__00242127);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024stop_00242128 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal CameraEffectList _0024effect_00242129;

			internal CameraEffect _0024self__00242130;

			public _0024(CameraEffectList effect, CameraEffect self_)
			{
				_0024effect_00242129 = effect;
				_0024self__00242130 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (currentEffect != _0024effect_00242129)
					{
						goto case 1;
					}
					result = (Yield(2, _0024self__00242130.StartCoroutine_Auto(_0024self__00242130.waitStarted())) ? 1 : 0);
					break;
				case 2:
					current.state = CameraEffectState.Ended;
					result = (Yield(3, _0024self__00242130.StartCoroutine_Auto(_0024self__00242130.waitEnded())) ? 1 : 0);
					break;
				case 3:
				case 4:
					if (current.state != CameraEffectState.Idle)
					{
						result = (YieldDefault(4) ? 1 : 0);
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

		internal CameraEffectList _0024effect_00242131;

		internal CameraEffect _0024self__00242132;

		public _0024stop_00242128(CameraEffectList effect, CameraEffect self_)
		{
			_0024effect_00242131 = effect;
			_0024self__00242132 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024effect_00242131, _0024self__00242132);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024waitStarted_00242133 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (current.state != CameraEffectState.Started)
					{
						result = (YieldDefault(2) ? 1 : 0);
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

		public override IEnumerator<object> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024waitEnded_00242134 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (current.state != CameraEffectState.EndAll)
					{
						result = (YieldDefault(2) ? 1 : 0);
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

		public override IEnumerator<object> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024doEffect_00242135 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal Transform _0024tr_00242136;

			internal CameraEffectList _0024effect_00242137;

			internal CameraEffect _0024self__00242138;

			public _0024(Transform tr, CameraEffectList effect, CameraEffect self_)
			{
				_0024tr_00242136 = tr;
				_0024effect_00242137 = effect;
				_0024self__00242138 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024tr_00242136 == null)
					{
						goto case 1;
					}
					if (_0024effect_00242137 == CameraEffectList.SlowMotionRotation)
					{
						result = (Yield(2, _0024self__00242138.StartCoroutine_Auto(_0024self__00242138.slowMotionRotationEffect(_0024tr_00242136))) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					if (_0024effect_00242137 == CameraEffectList.Rotation)
					{
						result = (Yield(3, _0024self__00242138.StartCoroutine_Auto(_0024self__00242138.rotationEffect(_0024tr_00242136))) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					if (_0024effect_00242137 == CameraEffectList.FollowObjectBehind)
					{
						result = (Yield(4, _0024self__00242138.StartCoroutine_Auto(_0024self__00242138.followObjectBehindEffect(_0024tr_00242136))) ? 1 : 0);
						break;
					}
					goto case 4;
				case 4:
					result = (YieldDefault(5) ? 1 : 0);
					break;
				case 5:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024tr_00242139;

		internal CameraEffectList _0024effect_00242140;

		internal CameraEffect _0024self__00242141;

		public _0024doEffect_00242135(Transform tr, CameraEffectList effect, CameraEffect self_)
		{
			_0024tr_00242139 = tr;
			_0024effect_00242140 = effect;
			_0024self__00242141 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024tr_00242139, _0024effect_00242140, _0024self__00242141);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024stopEffect_00242142 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal CameraEffectList _0024effect_00242143;

			internal CameraEffect _0024self__00242144;

			public _0024(CameraEffectList effect, CameraEffect self_)
			{
				_0024effect_00242143 = effect;
				_0024self__00242144 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024effect_00242143 == CameraEffectList.SlowMotionRotation)
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					if (_0024effect_00242143 == CameraEffectList.Rotation)
					{
						result = (YieldDefault(3) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					if (_0024effect_00242143 == CameraEffectList.FollowObjectBehind)
					{
						result = (Yield(4, _0024self__00242144.StartCoroutine_Auto(_0024self__00242144.followObjectBehindEffectStop())) ? 1 : 0);
						break;
					}
					goto case 4;
				case 4:
					result = (YieldDefault(5) ? 1 : 0);
					break;
				case 5:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal CameraEffectList _0024effect_00242145;

		internal CameraEffect _0024self__00242146;

		public _0024stopEffect_00242142(CameraEffectList effect, CameraEffect self_)
		{
			_0024effect_00242145 = effect;
			_0024self__00242146 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024effect_00242145, _0024self__00242146);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024start_00242147 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal Vector3 _0024objPos_00242148;

			internal float _0024speed_00242149;

			internal float _0024timer_00242150;

			internal Vector3 _0024pos_00242151;

			internal Quaternion _0024rot_00242152;

			internal Transform _0024tr_00242153;

			internal CameraEffect _0024self__00242154;

			public _0024(Transform tr, CameraEffect self_)
			{
				_0024tr_00242153 = tr;
				_0024self__00242154 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024objPos_00242148 = _0024tr_00242153.position;
					_0024self__00242154._fogColor = new Color32(0, 0, 0, 1);
					_0024speed_00242149 = 0.3f;
					if (currentEffect == CameraEffectList.SlowMotionRotation)
					{
						_0024speed_00242149 = 1f;
					}
					_0024timer_00242150 = 0f;
					_0024pos_00242151 = Vector3.zero;
					if (PathCamera.instance != null && PathCamera.isZoom())
					{
						_0024pos_00242151 = (_0024objPos_00242148 + cameraPosition) / 2f;
						_0024pos_00242151.y = cameraPosition.y;
					}
					else
					{
						_0024pos_00242151 = (_0024objPos_00242148 + cameraPosition) / 2f;
					}
					if (currentEffect == CameraEffectList.SlowMotionRotation)
					{
						_0024pos_00242151 = _0024objPos_00242148;
						_0024pos_00242151.y += 50f;
						if (!(_0024pos_00242151.x <= 0f))
						{
							_0024pos_00242151.x -= 40f;
						}
						else
						{
							_0024pos_00242151.x += 40f;
						}
					}
					if (currentEffect == CameraEffectList.SlowMotionRotation)
					{
						_0024self__00242154._fogStartDistance = Vector3.Distance(_0024pos_00242151, _0024objPos_00242148) - 25f;
						_0024self__00242154._fogEndDistance = Vector3.Distance(_0024pos_00242151, _0024objPos_00242148);
					}
					else
					{
						_0024self__00242154._fogStartDistance = Vector3.Distance(_0024pos_00242151, _0024objPos_00242148);
						_0024self__00242154._fogEndDistance = Vector3.Distance(_0024pos_00242151, _0024objPos_00242148) + 25f;
					}
					_0024rot_00242152 = Quaternion.LookRotation(_0024tr_00242153.position - _0024pos_00242151);
					_0024timer_00242150 = 1f;
					goto case 2;
				case 2:
					if (_0024timer_00242150 > 0f)
					{
						_0024timer_00242150 -= Time.deltaTime / _0024speed_00242149;
						_0024self__00242154.transform.position = Vector3.Lerp(_0024pos_00242151, cameraPosition, _0024timer_00242150);
						_0024self__00242154.transform.rotation = Quaternion.Lerp(_0024rot_00242152, cameraRotation, _0024timer_00242150);
						RenderSettings.fogColor = Color32.Lerp(_0024self__00242154._fogColor, renderFogColor, _0024timer_00242150);
						RenderSettings.fogStartDistance = Mathf.Lerp(_0024self__00242154._fogStartDistance, renderFogStartDistance, _0024timer_00242150);
						RenderSettings.fogEndDistance = Mathf.Lerp(_0024self__00242154._fogEndDistance, renderFogEndDistance, _0024timer_00242150);
						current.camera.backgroundColor = Color32.Lerp(_0024self__00242154._fogColor, cameraBackColor, _0024timer_00242150);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024self__00242154.transform.LookAt(_0024tr_00242153);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024tr_00242155;

		internal CameraEffect _0024self__00242156;

		public _0024start_00242147(Transform tr, CameraEffect self_)
		{
			_0024tr_00242155 = tr;
			_0024self__00242156 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024tr_00242155, _0024self__00242156);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024end_00242157 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024speed_00242158;

			internal float _0024timer_00242159;

			internal Vector3 _0024pos_00242160;

			internal Quaternion _0024rot_00242161;

			internal CameraEffect _0024self__00242162;

			public _0024(CameraEffect self_)
			{
				_0024self__00242162 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024speed_00242158 = 0.3f;
					_0024timer_00242159 = 0f;
					_0024pos_00242160 = _0024self__00242162.transform.position;
					_0024rot_00242161 = _0024self__00242162.transform.rotation;
					_0024timer_00242159 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00242159 < 1f)
					{
						_0024timer_00242159 += Time.deltaTime / _0024speed_00242158;
						_0024self__00242162.transform.position = Vector3.Lerp(_0024pos_00242160, cameraPosition, _0024timer_00242159);
						_0024self__00242162.transform.rotation = Quaternion.Lerp(_0024rot_00242161, cameraRotation, _0024timer_00242159);
						RenderSettings.fogColor = Color32.Lerp(_0024self__00242162._fogColor, renderFogColor, _0024timer_00242159);
						RenderSettings.fogStartDistance = Mathf.Lerp(_0024self__00242162._fogStartDistance, renderFogStartDistance, _0024timer_00242159);
						RenderSettings.fogEndDistance = Mathf.Lerp(_0024self__00242162._fogEndDistance, renderFogEndDistance, _0024timer_00242159);
						current.camera.backgroundColor = Color32.Lerp(_0024self__00242162._fogColor, cameraBackColor, _0024timer_00242159);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					App.normalView();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal CameraEffect _0024self__00242163;

		public _0024end_00242157(CameraEffect self_)
		{
			_0024self__00242163 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242163);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024rotationEffect_00242164 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal Vector3 _0024objPos_00242165;

			internal GameObject _0024tempGO_00242166;

			internal GameObject _0024tempGOInner_00242167;

			internal float _0024_00241086_00242168;

			internal Vector3 _0024_00241087_00242169;

			internal Transform _0024tr_00242170;

			internal CameraEffect _0024self__00242171;

			public _0024(Transform tr, CameraEffect self_)
			{
				_0024tr_00242170 = tr;
				_0024self__00242171 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					App.videoBuildingView();
					_0024objPos_00242165 = _0024tr_00242170.position;
					_0024tempGO_00242166 = new GameObject("TEMP");
					_0024tempGO_00242166.transform.position = _0024objPos_00242165;
					_0024tempGO_00242166.transform.localRotation = Quaternion.identity;
					_0024tempGOInner_00242167 = new GameObject("Inner");
					_0024tempGOInner_00242167.transform.parent = _0024tempGO_00242166.transform;
					_0024tempGOInner_00242167.transform.position = _0024self__00242171.transform.position;
					_0024tempGOInner_00242167.transform.localRotation = Quaternion.identity;
					goto case 2;
				case 2:
					if (current.state != CameraEffectState.Ended)
					{
						float num = (_0024_00241086_00242168 = _0024tempGO_00242166.transform.localEulerAngles.y + 0.1f);
						Vector3 vector = (_0024_00241087_00242169 = _0024tempGO_00242166.transform.localEulerAngles);
						float num2 = (_0024_00241087_00242169.y = _0024_00241086_00242168);
						Vector3 vector2 = (_0024tempGO_00242166.transform.localEulerAngles = _0024_00241087_00242169);
						_0024self__00242171.transform.position = _0024tempGOInner_00242167.transform.position;
						_0024self__00242171.transform.LookAt(_0024objPos_00242165);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					UnityEngine.Object.Destroy(_0024tempGO_00242166, 5f);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024tr_00242172;

		internal CameraEffect _0024self__00242173;

		public _0024rotationEffect_00242164(Transform tr, CameraEffect self_)
		{
			_0024tr_00242172 = tr;
			_0024self__00242173 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024tr_00242172, _0024self__00242173);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024followObjectBehindEffectStop_00242174 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Transition.stop();
					result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 2:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024followObjectBehindEffect_00242175 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal Transform _0024tr_00242176;

			internal CameraEffect _0024self__00242177;

			public _0024(Transform tr, CameraEffect self_)
			{
				_0024tr_00242176 = tr;
				_0024self__00242177 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					App.videoView();
					Transition.play(TransitionStyle.Fade, 0.5f);
					result = (Yield(2, new WaitForSeconds(0.2f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00242177.transform.parent = _0024tr_00242176;
					_0024self__00242177.transform.localPosition = Vector3.zero - Vector3.forward * 4f + Vector3.up;
					_0024self__00242177.transform.localRotation = Quaternion.identity;
					goto case 3;
				case 3:
					if (current.state != CameraEffectState.Ended)
					{
						result = (YieldDefault(3) ? 1 : 0);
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

		internal Transform _0024tr_00242178;

		internal CameraEffect _0024self__00242179;

		public _0024followObjectBehindEffect_00242175(Transform tr, CameraEffect self_)
		{
			_0024tr_00242178 = tr;
			_0024self__00242179 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024tr_00242178, _0024self__00242179);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024slowMotionRotationEffect_00242180 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					App.videoView();
					App.mainCameraMovement.shakeCamera(0.5f, 2f);
					result = (Yield(2, new WaitForSeconds(2f)) ? 1 : 0);
					break;
				case 2:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	public TiltShift compEffect1;

	public ContrastStretchEffect compEffect2;

	[NonSerialized]
	public static CameraEffectList currentEffect;

	[NonSerialized]
	public static float timeScale;

	[NonSerialized]
	public static Vector3 cameraPosition;

	[NonSerialized]
	public static Quaternion cameraRotation;

	[NonSerialized]
	public static CameraEffect current;

	public CameraEffectState state;

	[NonSerialized]
	public static int[] cameraCounter = new int[5];

	[NonSerialized]
	public static Color32 renderFogColor;

	[NonSerialized]
	public static float renderFogStartDistance;

	[NonSerialized]
	public static float renderFogEndDistance;

	[NonSerialized]
	public static Color32 cameraBackColor;

	public Transform realParent;

	private Color32 _fogColor;

	private float _fogStartDistance;

	private float _fogEndDistance;

	public virtual void Start()
	{
		current = this;
		realParent = transform.parent;
	}

	private void save()
	{
		transform.localPosition = Vector3.zero;
		transform.localRotation = Quaternion.identity;
		renderFogColor = RenderSettings.fogColor;
		renderFogStartDistance = RenderSettings.fogStartDistance;
		renderFogEndDistance = RenderSettings.fogEndDistance;
		cameraBackColor = camera.backgroundColor;
		timeScale = Time.timeScale;
		cameraPosition = transform.position;
		cameraRotation = transform.rotation;
	}

	private void load()
	{
		RenderSettings.fogColor = renderFogColor;
		RenderSettings.fogStartDistance = renderFogStartDistance;
		RenderSettings.fogEndDistance = renderFogEndDistance;
		Time.timeScale = timeScale;
		transform.position = cameraPosition;
		transform.rotation = cameraRotation;
		camera.backgroundColor = cameraBackColor;
		transform.localPosition = Vector3.zero;
		transform.localRotation = Quaternion.identity;
	}

	public virtual bool isFree()
	{
		return current.state == CameraEffectState.Idle;
	}

	public virtual void setEffectValue(CameraEffectList effect, float from, float to, float timer)
	{
		if (effect != CameraEffectList.Vignetting)
		{
			return;
		}
		Vignetting vignetting = ((Vignetting)GetComponent(typeof(Vignetting))) as Vignetting;
		if (vignetting != null)
		{
			vignetting.intensity = Mathf.Lerp(from, to, timer);
			if (vignetting.intensity == 0f)
			{
				vignetting.enabled = false;
			}
			if (!(vignetting.intensity <= 0f))
			{
				vignetting.enabled = true;
			}
		}
	}

	public virtual IEnumerator play(CameraEffectList effect, float duration, float from, float to)
	{
		return new _0024play_00242098(effect, duration, from, to, this).GetEnumerator();
	}

	public virtual IEnumerator play(Transform tr, CameraEffectList effect)
	{
		return new _0024play_00242112(tr, effect, this).GetEnumerator();
	}

	public virtual IEnumerator play(Transform tr, CameraEffectList effect, CameraEffectStartEnd startEndState)
	{
		return new _0024play_00242119(tr, effect, startEndState, this).GetEnumerator();
	}

	public virtual IEnumerator stop(CameraEffectList effect)
	{
		return new _0024stop_00242128(effect, this).GetEnumerator();
	}

	public virtual IEnumerator waitStarted()
	{
		return new _0024waitStarted_00242133().GetEnumerator();
	}

	public virtual IEnumerator waitEnded()
	{
		return new _0024waitEnded_00242134().GetEnumerator();
	}

	private bool counter(CameraEffectList effect)
	{
		int result;
		if (effect == CameraEffectList.SlowMotionRotation)
		{
			cameraCounter[0] = cameraCounter[0] + 1;
			result = 1;
		}
		else if (effect == CameraEffectList.Rotation)
		{
			cameraCounter[1] = cameraCounter[1] + 1;
			result = 1;
		}
		else
		{
			if (effect == CameraEffectList.FollowObjectBehind)
			{
				cameraCounter[2] = cameraCounter[2] + 1;
			}
			result = 0;
		}
		return (byte)result != 0;
	}

	private IEnumerator doEffect(Transform tr, CameraEffectList effect)
	{
		return new _0024doEffect_00242135(tr, effect, this).GetEnumerator();
	}

	private IEnumerator stopEffect(Transform tr, CameraEffectList effect)
	{
		return new _0024stopEffect_00242142(effect, this).GetEnumerator();
	}

	private IEnumerator start(Transform tr)
	{
		return new _0024start_00242147(tr, this).GetEnumerator();
	}

	private IEnumerator end()
	{
		return new _0024end_00242157(this).GetEnumerator();
	}

	private IEnumerator rotationEffect(Transform tr)
	{
		return new _0024rotationEffect_00242164(tr, this).GetEnumerator();
	}

	private IEnumerator followObjectBehindEffectStop()
	{
		return new _0024followObjectBehindEffectStop_00242174().GetEnumerator();
	}

	private IEnumerator followObjectBehindEffect(Transform tr)
	{
		return new _0024followObjectBehindEffect_00242175(tr, this).GetEnumerator();
	}

	private IEnumerator slowMotionRotationEffect(Transform tr)
	{
		return new _0024slowMotionRotationEffect_00242180().GetEnumerator();
	}
}
