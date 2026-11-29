using System;
using UnityEngine;
namespace CompilerGenerated
{
	[Serializable]
	internal sealed class _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240
	{
		protected __App_OnEnable_0024callable22_0024175_53__ _0024from;

		public _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240(__App_OnEnable_0024callable22_0024175_53__ from)
		{
			_0024from = from;
		}

		public void Invoke(int playerId, Component unitCommon)
		{
			_0024from(playerId, (UnitCommon)unitCommon);
		}

		public static GlobalEventsExt.OnUnitBuildEventHandler Adapt(__App_OnEnable_0024callable22_0024175_53__ from)
		{
			return new _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240(from).Invoke;
		}
	}
}
