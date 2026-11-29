using System;
using UnityEngine;
namespace CompilerGenerated
{
	[Serializable]
	internal sealed class _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241
	{
		protected __App_OnEnable_0024callable24_0024176_51__ _0024from;

		public _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241(__App_OnEnable_0024callable24_0024176_51__ from)
		{
			_0024from = from;
		}

		public void Invoke(int ownerId, int killerId, Component unitCommon)
		{
			_0024from(ownerId, killerId, (UnitCommon)unitCommon);
		}

		public static GlobalEventsExt.OnUnitDieEventHandler Adapt(__App_OnEnable_0024callable24_0024176_51__ from)
		{
			return new _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241(from).Invoke;
		}
	}
}
